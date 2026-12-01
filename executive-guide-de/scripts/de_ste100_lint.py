#!/usr/bin/env python3
"""ASD-STE100 (Deutsch), Jargon-, Link-, SVG- und Hygiene-Linter für den Nexus-Praxisleitfaden.

Prüft alle Markdown-Dateien (README.md, chapters/*.md) und alle SVGs (assets/*.svg)
ausschließlich mit der Python-Standardbibliothek und ohne Netzaufrufe:
1. Satzlänge (ASD-STE100-Prinzip): Fließtextsätze > 25 Wörter; Glossar-Definitionen > 20 Wörter;
   Handlungsschritte (Imperativ) > 20 Wörter. Tabellen, Codeblöcke, Überschriften und
   Abbildungszeilen werden strukturell getrennt geprüft.
2. Passiv-Prüfung (Deutsch): Vorgangspassiv mit wird/werden + Partizip II (Hauptsatz,
   Nebensatz, Modalpassiv) sowie wurde/wurden/worden.
3. Verbotener unübersetzter IT-Jargon im PO-Fließtext (ausgenommen die ausdrückliche
   Übersetzungstabelle „Geschäftsbegriff → Entsprechung im Architekturhandbuch“ im Glossar).
4. Verbotene Marketing-Floskeln (inklusive deutscher Beugungsformen).
5. Interne relative Markdown-Links (inkl. Datei- und Überschriften-Anker) sowie gültiges
   XML für alle 7 SVG-Grafiken in assets/*.svg.
6. Hygiene auf jeder Rohzeile (ohne Ausnahmen): keine /Users/-Pfade, keine 12-stelligen
   AWS-Konto-IDs, keine AKIA-/sk--Geheimnisse, keine KI-Anbieter-/Modellnamen.
"""

from __future__ import annotations

import argparse
import glob
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

GUIDE_ROOT = Path(__file__).resolve().parent.parent

# --- 2. Deutsche Passiv-Muster ---
# Partizip II im Deutschen steht im Prädikat kleingeschrieben; Großschreibung vermeidet
# Fehlalarme bei deutschen Substantiven wie „Gebiet“, „Gericht“ oder „Gesetz“.
NON_PASSIVE_PARTICIPLES = {
    "bekannt",
    "bereit",
    "bequem",
    "bewusst",
    "vertraut",
    "verwandt",
    "erlaubt",
    "geeignet",
    "gewohnt",
    "gesamt",
    "gesondert",
    "getrennt",
    "geordnet",
    "gezielt",
    "genannt",
    "überzeugt",
    "unerwartet",
    "unbekannt",
    "unbewusst",
}

STRONG_PASSIVE_PARTICIPLES = (
    "abgebrochen|abgeschlossen|abgewiesen|angegeben|angehoben|angenommen|angewiesen|"
    "aufgehoben|aufgenommen|aufgerufen|ausgegeben|ausgeschlossen|beibehalten|beschlossen|"
    "betroffen|durchbrochen|eingebunden|eingehalten|eingelesen|eingeschlossen|eingetragen|"
    "entzogen|entschieden|erhalten|erkannt|erlassen|erzwungen|festgehalten|freigegeben|"
    "gegeben|gehalten|gelesen|genommen|geschlossen|geschrieben|gesprochen|gestoßen|"
    "getragen|getroffen|gewonnen|herausgegeben|hinterlegt|nachgewiesen|übergeben|"
    "übernommen|übertragen|umgangen|unterbunden|unterbrochen|unterschrieben|verborgen|"
    "verboten|verbunden|vergeben|verhindert|verlassen|verloren|vermieden|versprochen|"
    "verworfen|vorgegeben|vorgeschrieben|weitergegeben|zurückgegeben|zurückgewiesen|"
    "zugewiesen"
)

PARTICIPLE_CORE = (
    r"(?:[a-zäöüß]*ge[a-zäöüß]+t"
    r"|[a-zäöüß]+iert"
    r"|(?:be|ent|emp|er|ver|zer|miss|über|unter|durch|wider)[a-zäöüß]{2,}t"
    rf"|(?:{STRONG_PASSIVE_PARTICIPLES}))"
)

# Hauptsatz-Passiv: „wird ... geprüft / protokolliert / freigegeben“ (innerhalb eines Satzes)
PASSIVE_MAIN_RE = re.compile(
    rf"\b(?P<aux>[Ww]ird|[Ww]erden)\b[^;:]{{1,65}}\b(?P<part>{PARTICIPLE_CORE})\b"
)

# Nebensatz- oder Modal-Passiv: „... geprüft wird / bestätigt werden“
PASSIVE_SUB_RE = re.compile(
    rf"\b(?P<part>{PARTICIPLE_CORE})\s+(?P<aux>wird|werden|wurde|wurden|worden)\b"
)

# Präteritum-/Perfekt-Passiv-Hilfsverben: „wurde“, „wurden“, „worden“
PASSIVE_PAST_RE = re.compile(r"\b(?:wurde[n]?|worden)\b", re.IGNORECASE)

# --- 3. Verbotener unübersetzter IT-Jargon im PO-Fließtext ---
FORBIDDEN_JARGON_TERMS: List[str] = [
    "mTLS",
    "SPIFFE",
    "SMT",
    "Wasm",
    "FORCE RLS",
    "PgBouncer",
    "vCluster",
    "Karpenter",
    "Cilium",
    "OpenTofu",
    "DSSE",
    "OSCAL",
    "SCITT",
    "seccomp-bpf",
    "DtNode",
    "ArcSwap",
    "PKCE",
    "OIDC",
    "Kubernetes",
    "Helm",
]

FORBIDDEN_JARGON_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    (
        term,
        re.compile(
            rf"(?<![A-Za-z0-9ÄÖÜäöüß_]){re.escape(term)}(?![A-Za-z0-9ÄÖÜäöüß_])",
            re.IGNORECASE,
        ),
    )
    for term in FORBIDDEN_JARGON_TERMS
]

# --- 4. Verbotene Marketing-Floskeln ---
MARKETING_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("nahtlos", re.compile(r"\bnahtlos(?:e[rnsm]?)?\b", re.IGNORECASE)),
    ("revolutionär", re.compile(r"\brevolution(?:ä|ae)r(?:e[rnsm]?)?\b", re.IGNORECASE)),
    ("ganzheitlich", re.compile(r"\bganzheitlich(?:e[rnsm]?)?\b", re.IGNORECASE)),
    ("synergetisch", re.compile(r"\bsynergetisch(?:e[rnsm]?)?\b", re.IGNORECASE)),
    ("state-of-the-art", re.compile(r"\bstate[\s-]+of[\s-]+the[\s-]+art\b", re.IGNORECASE)),
    ("best-in-class", re.compile(r"\bbest[\s-]+in[\s-]+class\b", re.IGNORECASE)),
]

# --- 6. Hygiene-Muster (Rohzeilenprüfung ohne Ausnahmen) ---
HYGIENE_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("macos_users_path", re.compile(r"/Users/")),
    ("windows_users_path", re.compile(r"C:\\Users\\")),
    ("linux_home_path", re.compile(r"/home/[a-zA-Z0-9._-]+/")),
    ("aws_account_arn", re.compile(r"arn:aws:[a-z0-9-]+:[a-z0-9-]*:\d{12}:")),
    ("aws_account_12digit", re.compile(r"(?<![0-9a-fA-F])\d{12}(?![0-9a-fA-F])")),
    ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA|AIDA|AROA|AIPA)[0-9A-Z]{0,16}\b")),
    ("sk_secret_prefix", re.compile(r"(?<![A-Za-z0-9ÄÖÜäöüß])sk-[A-Za-z0-9_-]*")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (
        "token_secret",
        re.compile(
            r"\b(?:ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}|"
            r"glpat-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,})\b"
        ),
    ),
    (
        "jwt_literal",
        re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    ),
    (
        "ai_name",
        re.compile(
            r"\b(?:claude|fable|anthropic|gemini|antigravity|openai|chatgpt)\b",
            re.IGNORECASE,
        ),
    ),
]

# Deutsche Abkürzungen, deren Punkt kein Satzende markiert.
SINGLE_ABBREVS = (
    "Abs",
    "Art",
    "Abb",
    "Kap",
    "Tab",
    "Nr",
    "Min",
    "Std",
    "Sek",
    "Mio",
    "Mrd",
    "ca",
    "vs",
    "vgl",
    "ggf",
    "bzw",
    "inkl",
    "exkl",
    "max",
    "min",
    "usw",
    "etc",
    "Dr",
    "Prof",
    "St",
    "S",
)

MULTI_ABBREV_RE = re.compile(r"\b(?:z\.\s*B\.|d\.\s*h\.|u\.\s*a\.|o\.\s*ä\.|i\.\s*d\.\s*R\.)")

ORDINAL_LEAD_WORDS = (
    "am|ab|zum|zur|bis|vom|im|den|dem|der|die|das|ein|eine|einem|einen|einer|eines|"
    "als|für|mit|nach|seit|über|unter|vor|gegen|jede|jeder|jedes|jedem|jeden|"
    "diese|dieser|dieses|diesem|diesen|weitere|weiteren|weiterer"
)
ORDINAL_AFTER_WORD_RE = re.compile(
    rf"\b({ORDINAL_LEAD_WORDS})\s+(\d{{1,3}})\.(?=\s+[A-ZÄÖÜa-zäöüß])",
    re.IGNORECASE,
)
ORDINAL_MONTH_RE = re.compile(
    r"\b(\d{1,2})\.(?=\s+(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\b)"
)

# Typische deutsche Imperativformen (Sie-Form) für Handlungsschritte (max. 20 Wörter).
PROCEDURAL_SIE_RE = re.compile(
    r"^(?:[A-ZÄÖÜ][a-zäöüß-]+en)\s+Sie\b"
)


@dataclass
class Issue:
    category: str
    file: str
    line: int
    detail: str
    snippet: str


def github_slug(heading: str) -> str:
    """Näherung an GitHub-Markdown-Anker-Slugs inkl. deutscher Umlaute."""
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*_~]", "", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return text


def collect_headings(path: Path) -> Set[str]:
    slugs: Set[str] = set()
    counts: Dict[str, int] = defaultdict(int)
    in_fence = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^\s*#{1,6}\s+(.*)$", line)
        if m:
            base = github_slug(m.group(1))
            if counts[base] == 0:
                slugs.add(base)
            else:
                slugs.add(f"{base}-{counts[base]}")
            counts[base] += 1
    return slugs


def strip_markdown_keep_text(text: str) -> str:
    """Entfernt Markdown-Syntax und URLs, behält aber lesbaren Text und Inline-Code-Inhalt."""
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"(\*\*|__|~~)", "", text)
    text = re.sub(r"(?<!\w)\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"\1", text)
    return text


def strip_inline_code(text: str) -> str:
    """Ersetzt Inline-Code-Spans durch Platzhalter für grammatische Prüfungen."""
    return re.sub(r"`[^`]*`", " CODE ", text)


def count_words(sentence: str) -> int:
    clean = strip_markdown_keep_text(sentence)
    clean = clean.replace("`", "")
    tokens = clean.split()
    return sum(1 for tok in tokens if re.search(r"[A-Za-z0-9ÄÖÜäöüß]", tok))


def split_sentences(text: str) -> List[str]:
    """Zerlegt deutschen Markdown-Fließtext robust in Sätze (schützt Code, Zahlen, Ordinalia, Abkürzungen)."""
    code_spans: List[str] = []

    def _save_code(m: re.Match[str]) -> str:
        idx = len(code_spans)
        code_spans.append(m.group(0))
        return f"__CODE{idx}__"

    protected = re.sub(r"`[^`]+`", _save_code, text)
    # Linkziele entfernen, damit Punkte in Dateinamen/URLs keine Sätze trennen.
    protected = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", protected)

    # Zahlen mit Tausender-/Dezimalpunkten oder Versionen schützen (z. B. 4.600, 1.500,00, 1.2.3).
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", protected)
    protected = re.sub(r"\.{2,}", lambda m: "<DOT>" * len(m.group(0)), protected)

    # Deutsche Ordinalzahlen schützen (z. B. „die 22. Fähigkeit“, „am 31. März“, „1. Start“).
    protected = ORDINAL_AFTER_WORD_RE.sub(r"\1 \2<DOT>", protected)
    protected = ORDINAL_MONTH_RE.sub(r"\1<DOT>", protected)
    protected = re.sub(r"^(\s*(?:\*\*)?\d{1,2})\.(?=\s+[A-ZÄÖÜ])", r"\1<DOT>", protected)

    # Dateinamen/Bezeichner mit Punkt außerhalb von Backticks schützen (z. B. kern.journal).
    protected = re.sub(
        r"\b([A-Za-zÄÖÜäöüß_][A-Za-z0-9ÄÖÜäöüß_-]*)\.([a-zäöüß][A-Za-z0-9ÄÖÜäöüß_-]*)\b",
        r"\1<DOT>\2",
        protected,
    )

    # Mehrteilige und einteilige deutsche Abkürzungen schützen.
    protected = MULTI_ABBREV_RE.sub(lambda m: m.group(0).replace(".", "<DOT>"), protected)
    for ab in SINGLE_ABBREVS:
        protected = re.sub(
            rf"\b{re.escape(ab)}\.(?=\s|$|[)\],;:])",
            f"{ab}<DOT>",
            protected,
        )

    # An Satzschlusszeichen trennen (inkl. mehrfacher schließender Zeichen wie **, “, )).
    marked = re.sub(
        r"([.!?](?:['\"“»\)\]\*])*)(?:\s+|$)",
        r"\1<SENT_SPLIT>",
        protected.strip(),
    )
    raw_parts = marked.split("<SENT_SPLIT>")

    sentences: List[str] = []
    for part in raw_parts:
        s = part.strip()
        if not s:
            continue
        s = s.replace("<DOT>", ".")
        s = re.sub(r"__CODE(\d+)__", lambda m: code_spans[int(m.group(1))], s)
        sentences.append(s)
    return sentences


def check_passive_german(
    text_no_code: str,
    rel: str,
    lineno: int,
    snippet_src: str,
    issues: List[Issue],
    context_prefix: str = "",
) -> None:
    """Prüft deutschen Text auf typische Passiv-Konstruktionen."""
    reported_spans: List[Tuple[int, int]] = []

    for m in PASSIVE_SUB_RE.finditer(text_no_code):
        part = m.group("part").lower()
        if part in NON_PASSIVE_PARTICIPLES:
            continue
        reported_spans.append(m.span())
        issues.append(
            Issue(
                category="passive_voice",
                file=rel,
                line=lineno,
                detail=f"{context_prefix}Deutsches Passiv (Nebensatz/Modal): {m.group(0)!r}",
                snippet=snippet_src[:150],
            )
        )

    for m in PASSIVE_MAIN_RE.finditer(text_no_code):
        if any(a <= m.start() < b or a < m.end() <= b for a, b in reported_spans):
            continue
        part = m.group("part").lower()
        if part in NON_PASSIVE_PARTICIPLES:
            continue
        reported_spans.append(m.span())
        issues.append(
            Issue(
                category="passive_voice",
                file=rel,
                line=lineno,
                detail=f"{context_prefix}Deutsches Passiv (wird/werden + Partizip): {m.group(0)!r}",
                snippet=snippet_src[:150],
            )
        )

    for m in PASSIVE_PAST_RE.finditer(text_no_code):
        if any(a <= m.start() < b or a < m.end() <= b for a, b in reported_spans):
            continue
        reported_spans.append(m.span())
        issues.append(
            Issue(
                category="passive_voice",
                file=rel,
                line=lineno,
                detail=f"{context_prefix}Deutsches Passiv (wurde/wurden/worden): {m.group(0)!r}",
                snippet=snippet_src[:150],
            )
        )


def check_jargon_and_marketing(
    visible_text: str,
    rel: str,
    lineno: int,
    snippet_src: str,
    issues: List[Issue],
    exempt_jargon: bool = False,
    context_prefix: str = "",
) -> None:
    """Prüft sichtbaren Text (inkl. Inline-Code, aber ohne Link-URLs) auf IT-Jargon und Marketing-Floskeln."""
    if not exempt_jargon:
        for term, pat in FORBIDDEN_JARGON_PATTERNS:
            for m in pat.finditer(visible_text):
                issues.append(
                    Issue(
                        category="forbidden_jargon",
                        file=rel,
                        line=lineno,
                        detail=f"{context_prefix}Verbotener IT-Jargon ({term}): {m.group(0)!r}",
                        snippet=snippet_src[:150],
                    )
                )

    for term, pat in MARKETING_PATTERNS:
        for m in pat.finditer(visible_text):
            issues.append(
                Issue(
                    category="marketing_buzzword",
                    file=rel,
                    line=lineno,
                    detail=f"{context_prefix}Verbotene Marketing-Floskel ({term}): {m.group(0)!r}",
                    snippet=snippet_src[:150],
                )
            )


def lint_markdown_file(
    path: Path,
    guide_root: Path,
    heading_cache: Dict[Path, Set[str]],
) -> List[Issue]:
    issues: List[Issue] = []
    rel = str(path.relative_to(guide_root))
    raw_text = path.read_text(encoding="utf-8")
    lines = raw_text.splitlines()
    is_glossary = path.name == "anhang-glossar.md"

    def get_headings(target_path: Path) -> Set[str]:
        resolved = target_path.resolve()
        if resolved not in heading_cache and resolved.exists() and resolved.suffix == ".md":
            heading_cache[resolved] = collect_headings(resolved)
        return heading_cache.get(resolved, set())

    # --- 6. Hygiene auf JEDER Rohzeile (inkl. Codeblöcke, Tabellen, Links) ---
    for lineno, line in enumerate(lines, 1):
        for rule_name, pat in HYGIENE_PATTERNS:
            for m in pat.finditer(line):
                issues.append(
                    Issue(
                        category="hygiene",
                        file=rel,
                        line=lineno,
                        detail=f"Hygiene-Verstoß ({rule_name}): {m.group(0)!r}",
                        snippet=line.strip()[:140],
                    )
                )

    # --- 5. Interne relative Markdown-Links & Bildreferenzen (außerhalb Codeblöcken) ---
    in_fence = False
    for lineno, line in enumerate(lines, 1):
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        checked_targets_on_line: Set[str] = set()
        for m in re.finditer(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", line):
            is_img, _label, target = m.group(1) == "!", m.group(2), m.group(3)
            if re.match(r"^(?:https?|mailto):", target, re.IGNORECASE):
                continue
            checked_targets_on_line.add(target)
            if target.startswith("#"):
                anchor = target[1:]
                if anchor not in get_headings(path):
                    issues.append(
                        Issue(
                            category="broken_link",
                            file=rel,
                            line=lineno,
                            detail=f"Defekter interner Anker: {target}",
                            snippet=line.strip()[:140],
                        )
                    )
                continue

            file_part, _, anchor = target.partition("#")
            checked_targets_on_line.add(file_part)
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                kind = "Fehlende Abbildung" if is_img else "Defekter relativer Link"
                issues.append(
                    Issue(
                        category="broken_link",
                        file=rel,
                        line=lineno,
                        detail=f"{kind}: {target}",
                        snippet=line.strip()[:140],
                    )
                )
            elif anchor and resolved.suffix == ".md":
                if anchor not in get_headings(resolved):
                    issues.append(
                        Issue(
                            category="broken_link",
                            file=rel,
                            line=lineno,
                            detail=f"Defekter Ziel-Anker: {target}",
                            snippet=line.strip()[:140],
                        )
                    )

        # Backtick-Referenzen auf assets/fig-*.svg oder chapters/*.md prüfen (ohne Duplikate)
        for m in re.finditer(r"`((?:\.\./)?(?:assets/fig-[^`]+\.svg|chapters/[^`]+\.md))`", line):
            ref = m.group(1)
            if ref in checked_targets_on_line:
                continue
            resolved = (path.parent / ref).resolve()
            if not resolved.exists():
                issues.append(
                    Issue(
                        category="broken_link",
                        file=rel,
                        line=lineno,
                        detail=f"Fehlender referenzierter Pfad: {ref}",
                        snippet=line.strip()[:140],
                    )
                )

    # --- 1, 2, 3, 4: Strukturelle Markdown-Analyse ---
    in_fence = False
    current_h2 = ""
    para_lines: List[Tuple[int, str]] = []
    bq_lines: List[Tuple[int, str]] = []

    def is_in_glossary_bridge_section() -> bool:
        return is_glossary and (
            "übersetzungstabelle" in current_h2.lower()
            or ("geschäftsbegriff" in current_h2.lower() and "architekturhandbuch" in current_h2.lower())
        )

    def is_in_glossary_defs_section() -> bool:
        return is_glossary and "verbindliche geschäfts- und nexus-begriffe" in current_h2.lower()

    def check_block(
        text: str,
        lineno: int,
        limit: int,
        kind: str,
        check_length: bool,
        exempt_jargon: bool = False,
    ) -> None:
        if check_length:
            for sent in split_sentences(text):
                wc = count_words(sent)
                if wc > limit:
                    issues.append(
                        Issue(
                            category="sentence_length",
                            file=rel,
                            line=lineno,
                            detail=f"{kind}-Satz hat {wc} Wörter (Grenze {limit})",
                            snippet=sent[:150],
                        )
                    )

        # Sichtbarer Text behält Inline-Code für Jargon- und Marketing-Prüfung, entfernt aber URLs.
        visible = strip_markdown_keep_text(text)
        check_jargon_and_marketing(
            visible_text=visible,
            rel=rel,
            lineno=lineno,
            snippet_src=text,
            issues=issues,
            exempt_jargon=exempt_jargon,
        )

        # Grammatische Passiv-Prüfung satzweise (ohne Inline-Code-Bezeichner).
        for sent in split_sentences(text):
            prose_sent = strip_inline_code(strip_markdown_keep_text(sent))
            check_passive_german(
                text_no_code=prose_sent,
                rel=rel,
                lineno=lineno,
                snippet_src=sent,
                issues=issues,
            )

    def flush_paragraph() -> None:
        nonlocal para_lines
        if not para_lines:
            return
        start_line = para_lines[0][0]
        joined = " ".join(s.strip() for _, s in para_lines)
        para_lines = []

        # Reine Bildzeilen und kursive Abbildungs-Unterschriften separat behandeln.
        if re.match(r"^\s*!\[", joined):
            alt_m = re.match(r"^\s*!\[([^\]]*)\]", joined)
            if alt_m and alt_m.group(1).strip():
                check_block(alt_m.group(1), start_line, limit=25, kind="Abbildungs-Alttext", check_length=False)
            return
        if re.match(r"^\s*[\*_]Abbildung\b.*[\*_]\s*$", joined):
            check_block(joined, start_line, limit=25, kind="Abbildungszeile", check_length=False)
            return

        check_block(joined, start_line, limit=25, kind="Fließtext", check_length=True)

    def flush_blockquote() -> None:
        nonlocal bq_lines
        if not bq_lines:
            return
        start_line = bq_lines[0][0]
        joined = " ".join(s.strip() for _, s in bq_lines)
        bq_lines = []
        if joined:
            check_block(joined, start_line, limit=25, kind="Hinweisbox", check_length=True)

    i = 0
    n = len(lines)
    while i < n:
        lineno = i + 1
        line = lines[i]

        if re.match(r"^\s*```", line):
            flush_paragraph()
            flush_blockquote()
            in_fence = not in_fence
            i += 1
            continue
        if in_fence:
            i += 1
            continue

        stripped = line.strip()

        # Leerzeile oder Trennlinie
        if not stripped or re.match(r"^(?:---+|\*\*\*+|___+)$", stripped):
            flush_paragraph()
            flush_blockquote()
            i += 1
            continue

        # Überschriften (Satzlänge getrennt/ausgenommen, Passiv/Jargon/Marketing geprüft)
        h_m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if h_m:
            flush_paragraph()
            flush_blockquote()
            level = len(h_m.group(1))
            heading_text = h_m.group(2).strip()
            if level == 2:
                current_h2 = heading_text
            check_block(heading_text, lineno, limit=25, kind="Überschrift", check_length=False)
            i += 1
            continue

        # Tabellenzeilen: Zellen einzeln prüfen; Glossar-Definitionen max. 20 Wörter;
        # Brückentabelle im Glossar von IT-Jargon ausgenommen.
        if stripped.startswith("|"):
            flush_paragraph()
            flush_blockquote()
            if not re.match(r"^\|[\s:\-|]+\|$", stripped):
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                in_bridge_table = is_in_glossary_bridge_section()
                in_defs_table = is_in_glossary_defs_section()

                # Kopfzeilen erkennen
                is_header_row = (
                    i + 1 < n
                    and lines[i + 1].strip().startswith("|")
                    and bool(re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()))
                )

                for c_idx, cell in enumerate(cells):
                    if not cell:
                        continue
                    # Glossar-Definitionen: max. 20 Wörter insgesamt pro Definitionszelle
                    if in_defs_table and not is_header_row and c_idx == 1:
                        wc = count_words(cell)
                        if wc > 20:
                            issues.append(
                                Issue(
                                    category="sentence_length",
                                    file=rel,
                                    line=lineno,
                                    detail=f"Glossar-Definition hat {wc} Wörter (Grenze 20)",
                                    snippet=cell[:150],
                                )
                            )
                        check_block(
                            cell,
                            lineno,
                            limit=20,
                            kind="Glossar-Definition",
                            check_length=False,
                            exempt_jargon=False,
                        )
                    else:
                        # Übrige Tabellenzellen: Satzlänge sinnvoll pro Zelle (max. 25 Wörter je Satz)
                        check_block(
                            cell,
                            lineno,
                            limit=25,
                            kind="Tabellenzelle",
                            check_length=(not is_header_row and not in_bridge_table),
                            exempt_jargon=in_bridge_table,
                        )
            i += 1
            continue

        # Eigenständige Bildzeile oder kursive Abbildungszeile
        if re.match(r"^!\[", stripped):
            flush_paragraph()
            flush_blockquote()
            alt_m = re.match(r"^!\[([^\]]*)\]", stripped)
            if alt_m and alt_m.group(1).strip():
                check_block(alt_m.group(1), lineno, limit=25, kind="Abbildungs-Alttext", check_length=False)
            i += 1
            continue

        if re.match(r"^[\*_]Abbildung\b.*[\*_]$", stripped):
            flush_paragraph()
            flush_blockquote()
            check_block(stripped, lineno, limit=25, kind="Abbildungszeile", check_length=False)
            i += 1
            continue

        # Blockzitate / Hinweisboxen
        bq_m = re.match(r"^>\s?(.*)$", stripped)
        if bq_m:
            flush_paragraph()
            inner = bq_m.group(1).strip()
            if not inner:
                flush_blockquote()
            else:
                bq_lines.append((lineno, inner))
            i += 1
            continue
        else:
            flush_blockquote()

        # Aufzählungs- und nummerierte Listenpunkte (inkl. eingerückter Folgezeilen)
        li_m = re.match(r"^(\s*)(?:(\d+)\.|([-*+]))\s+(.*)$", line)
        if li_m:
            flush_paragraph()
            indent = len(li_m.group(1))
            is_num = li_m.group(2) is not None
            item_parts = [li_m.group(4).strip()]
            j = i + 1
            while j < n:
                nxt = lines[j]
                if not nxt.strip():
                    break
                if re.match(r"^\s*(?:```|#|\||>|---|\*\*\*)", nxt):
                    break
                if re.match(r"^\s*(?:\d+\.|[-*+])\s+", nxt):
                    break
                if len(nxt) - len(nxt.lstrip()) > indent:
                    item_parts.append(nxt.strip())
                    j += 1
                else:
                    break

            item_text = " ".join(item_parts)
            plain_item = strip_markdown_keep_text(item_text).strip()
            is_procedural = is_num and bool(PROCEDURAL_SIE_RE.match(plain_item))
            check_block(
                item_text,
                lineno,
                limit=20 if is_procedural else 25,
                kind="Handlungsschritt" if is_procedural else "Listenpunkt",
                check_length=True,
            )
            i = j
            continue

        # Reguläre Absatzzeile
        para_lines.append((lineno, stripped))
        i += 1

    flush_paragraph()
    flush_blockquote()
    return issues


def lint_svg_file(path: Path, guide_root: Path) -> List[Issue]:
    issues: List[Issue] = []
    rel = str(path.relative_to(guide_root))
    raw_text = path.read_text(encoding="utf-8")

    # 6. Hygiene auf jeder Rohzeile des SVG
    for lineno, line in enumerate(raw_text.splitlines(), 1):
        for rule_name, pat in HYGIENE_PATTERNS:
            for m in pat.finditer(line):
                issues.append(
                    Issue(
                        category="hygiene",
                        file=rel,
                        line=lineno,
                        detail=f"Hygiene-Verstoß ({rule_name}): {m.group(0)!r}",
                        snippet=line.strip()[:140],
                    )
                )

    # 5. Gültiges XML parsen
    try:
        root = ET.fromstring(raw_text)
    except ET.ParseError as exc:
        issues.append(
            Issue(
                category="svg_xml",
                file=rel,
                line=1,
                detail=f"Ungültiges SVG-XML: {exc}",
                snippet="",
            )
        )
        return issues

    root_tag = root.tag.split("}")[-1]
    if root_tag != "svg":
        issues.append(
            Issue(
                category="svg_xml",
                file=rel,
                line=1,
                detail=f"Unerwartetes Wurzelelement: <{root_tag}> statt <svg>",
                snippet="",
            )
        )

    # 2, 3, 4. Sichtbare Texte in <text>, <title>, <desc> auf Passiv, IT-Jargon und Marketing prüfen
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag not in {"text", "title", "desc"}:
            continue
        txt = " ".join(part.strip() for part in elem.itertext() if part.strip())
        if not txt:
            continue
        prefix = f"SVG <{tag}>: "
        check_jargon_and_marketing(
            visible_text=txt,
            rel=rel,
            lineno=0,
            snippet_src=txt,
            issues=issues,
            exempt_jargon=False,
            context_prefix=prefix,
        )
        for sent in split_sentences(txt):
            check_passive_german(
                text_no_code=sent,
                rel=rel,
                lineno=0,
                snippet_src=sent,
                issues=issues,
                context_prefix=prefix,
            )

    return issues


def run_audit(guide_root: Path) -> Dict[str, object]:
    md_files = [guide_root / "README.md"] + sorted(
        Path(p) for p in glob.glob(str(guide_root / "chapters" / "*.md"))
    )
    md_files = [f for f in md_files if f.exists()]

    assets_dir = guide_root / "assets"
    svg_files = sorted(assets_dir.glob("*.svg")) if assets_dir.exists() else []

    heading_cache: Dict[Path, Set[str]] = {f.resolve(): collect_headings(f) for f in md_files}

    all_issues: List[Issue] = []
    for f in md_files:
        all_issues.extend(lint_markdown_file(f, guide_root, heading_cache))
    for sp in svg_files:
        all_issues.extend(lint_svg_file(sp, guide_root))

    # Prüfen, ob alle 7 SVGs vorhanden und in Markdown referenziert sind.
    if len(svg_files) != 7:
        all_issues.append(
            Issue(
                category="svg_xml",
                file="assets",
                line=0,
                detail=f"Erwartet 7 SVGs in assets/*.svg, gefunden: {len(svg_files)}",
                snippet=", ".join(p.name for p in svg_files),
            )
        )

    referenced_svgs: Set[str] = set()
    for f in md_files:
        for m in re.finditer(r"([a-zA-Z0-9._-]+\.svg)", f.read_text(encoding="utf-8")):
            referenced_svgs.add(m.group(1))
    orphan_svgs = sorted({p.name for p in svg_files} - referenced_svgs)
    for orphan in orphan_svgs:
        all_issues.append(
            Issue(
                category="broken_link",
                file=f"assets/{orphan}",
                line=0,
                detail=f"Nicht referenzierte SVG-Datei: assets/{orphan}",
                snippet="",
            )
        )

    categories = [
        "sentence_length",
        "passive_voice",
        "forbidden_jargon",
        "marketing_buzzword",
        "broken_link",
        "svg_xml",
        "hygiene",
    ]
    by_category: Dict[str, int] = {k: 0 for k in categories}
    by_file: Dict[str, Dict[str, int]] = {}
    for f in md_files + svg_files:
        rel = str(f.relative_to(guide_root))
        by_file[rel] = {k: 0 for k in categories}

    for iss in all_issues:
        by_category[iss.category] = by_category.get(iss.category, 0) + 1
        if iss.file not in by_file:
            by_file[iss.file] = {k: 0 for k in categories}
        by_file[iss.file][iss.category] = by_file[iss.file].get(iss.category, 0) + 1

    return {
        "files_checked": len(md_files) + len(svg_files),
        "markdown_files_checked": len(md_files),
        "svg_files_checked": len(svg_files),
        "total_issues": len(all_issues),
        "counts_by_category": by_category,
        "counts_by_file": by_file,
        "orphan_svgs": orphan_svgs,
        "issues": [asdict(iss) for iss in all_issues],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="ASD-STE100 (Deutsch), Jargon-, Link-, SVG- und Hygiene-Linter"
    )
    parser.add_argument("--root", type=Path, default=GUIDE_ROOT)
    parser.add_argument("--json", action="store_true", help="Vollständigen JSON-Bericht ausgeben")
    parser.add_argument("--summary", action="store_true", help="Nur JSON-Zusammenfassung ausgeben")
    parser.add_argument("--file", type=str, default=None, help="Ausgabe auf passenden Dateipfad filtern")
    parser.add_argument("--category", type=str, default=None, help="Ausgabe auf Kategorie filtern")
    args = parser.parse_args()

    report = run_audit(args.root)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    elif args.summary:
        summary = {k: v for k, v in report.items() if k != "issues"}
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"Files checked: {report['files_checked']} ({report['markdown_files_checked']} Markdown, {report['svg_files_checked']} SVG)")
        print(f"Total issues: {report['total_issues']}")
        print("By category:", json.dumps(report["counts_by_category"], ensure_ascii=False))
        if report["orphan_svgs"]:
            print("Orphan SVGs:", report["orphan_svgs"])
        print()
        for iss in report["issues"]:
            if args.file and args.file not in iss["file"]:
                continue
            if args.category and iss["category"] != args.category:
                continue
            print(f"[{iss['category']}] {iss['file']}:{iss['line']} — {iss['detail']}")
            if iss["snippet"]:
                print(f"    {iss['snippet']}")

    return 0 if report["total_issues"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
