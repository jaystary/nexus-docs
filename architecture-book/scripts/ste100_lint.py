#!/usr/bin/env python3
"""ASD-STE100 compliance and hygiene linter for the Nexus Architecture Book.

Checks all chapters/*.md and README.md for:
1. Sentence length (>25 words descriptive, >20 words procedural steps),
   ignoring code blocks, tables, headings, and figure captions.
2. Passive-voice constructions.
3. Banned non-STE100 words and buzzwords.
4. Broken internal links and missing ../assets/fig-*.svg image references.
5. Hygiene violations (12-digit AWS account IDs, /Users/ paths, secrets, AI attribution).
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

BOOK_ROOT = Path(__file__).resolve().parent.parent

# Procedural imperative verbs that mark a bullet or numbered item as a procedure step.
IMPERATIVE_VERBS = {
    "add", "apply", "approve", "archive", "audit", "avoid", "backup", "bind",
    "block", "build", "call", "check", "choose", "clear", "close", "commit",
    "compare", "compile", "configure", "confirm", "connect", "copy", "create",
    "decrypt", "define", "delete", "deploy", "disable", "draft", "drop", "enable",
    "encrypt", "enforce", "exclude", "execute", "export", "extract", "fetch", "fix",
    "follow", "forbid", "generate", "guard", "hash", "hide", "import", "inject",
    "inspect", "install", "isolate", "keep", "kill", "launch", "limit", "link",
    "list", "load", "lock", "log", "map", "match", "merge", "migrate", "mirror",
    "mount", "move", "name", "never", "obey", "omit", "open", "parse", "pass",
    "pause", "pin", "plan", "preserve", "prevent", "print", "project", "prove",
    "prune", "publish", "pull", "push", "quarantine", "query", "read", "reconcile",
    "record", "redact", "register", "reject", "release", "reload", "remove",
    "replace", "replay", "report", "request", "require", "resolve", "restart",
    "restore", "restrict", "return", "review", "revoke", "rewrite", "rotate",
    "route", "run", "save", "scale", "scan", "seal", "select", "send", "separate",
    "serve", "set", "show", "sign", "skip", "snapshot", "split", "stamp", "start",
    "stop", "store", "strip", "study", "submit", "swap", "sync", "test", "trace",
    "track", "trigger", "turn", "unify", "update", "upload", "use", "validate",
    "verify", "wait", "write",
}

PROCEDURAL_LEADIN_RE = re.compile(
    r"(?i)\b(steps?|procedure|obey these rules|follow these|run (two|three|four|five|\d+) steps|"
    r"choose a reading path|follows asd-ste100|verify|checklist|before you|after .+? syncs|"
    r"confines all threads|verifies .+? offline)\b"
)

# Banned non-STE100 terms (prose only; inline backtick citations in style rules excluded).
BANNED_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("utilize", re.compile(r"\butiliz(?:e|es|ed|ing|ation)\b", re.IGNORECASE)),
    ("leverage", re.compile(r"\bleverag(?:e|es|ed|ing)\b", re.IGNORECASE)),
    ("facilitate", re.compile(r"\bfacilitat(?:e|es|ed|ing|ion)\b", re.IGNORECASE)),
    ("empower", re.compile(r"\bempower(?:s|ed|ing|ment)?\b", re.IGNORECASE)),
    ("in order to", re.compile(r"\bin\s+order\s+to\b", re.IGNORECASE)),
    ("prior to", re.compile(r"\bprior\s+to\b", re.IGNORECASE)),
    ("subsequent to", re.compile(r"\bsubsequent\s+to\b", re.IGNORECASE)),
    ("approximately", re.compile(r"\bapproximately\b", re.IGNORECASE)),
    ("numerous", re.compile(r"\bnumerous\b", re.IGNORECASE)),
    ("ensure", re.compile(r"\bensur(?:e|es|ed|ing)\b", re.IGNORECASE)),
    ("multiple", re.compile(r"\bmultiple\b", re.IGNORECASE)),
    ("via", re.compile(r"\bvia\b", re.IGNORECASE)),
    ("employ", re.compile(r"\bemploy(?:s|ed|ing)?\b", re.IGNORECASE)),
    ("provide", re.compile(r"\bprovid(?:e|es|ed|ing)\b", re.IGNORECASE)),
    ("allow", re.compile(r"\ballow(?:s|ed|ing)?\b", re.IGNORECASE)),
    ("perform", re.compile(r"\bperform(?:s|ed|ing)?\b", re.IGNORECASE)),
    ("enable", re.compile(r"\benabl(?:e|es|ed|ing)\b", re.IGNORECASE)),
    ("several", re.compile(r"\bseveral\b", re.IGNORECASE)),
    ("various", re.compile(r"\bvarious\b", re.IGNORECASE)),
    ("may", re.compile(r"\bmay\b", re.IGNORECASE)),
    ("might", re.compile(r"\bmight\b", re.IGNORECASE)),
    ("should", re.compile(r"\bshould\b", re.IGNORECASE)),
    ("beats", re.compile(r"\bbeat(?:s|ing)?\b", re.IGNORECASE)),
]

# Subjectless third-person singular verbs at the start of a bullet sentence.
SUBJECTLESS_3SG_VERBS = {
    "accepts", "adds", "applies", "attaches", "audits", "binds", "blocks", "builds",
    "calls", "checks", "compiles", "computes", "confines", "confirms", "connects",
    "copies", "creates", "decides", "declares", "deletes", "denies", "deploys",
    "detects", "drops", "emits", "encrypts", "enforces", "evaluates", "executes",
    "exports", "extracts", "fetches", "filters", "forces", "generates", "guards",
    "handles", "hashes", "hides", "holds", "imports", "injects", "inspects",
    "installs", "isolates", "keeps", "kills", "launches", "limits", "links",
    "lists", "loads", "locks", "logs", "lowers", "maps", "matches", "merges",
    "migrates", "mirrors", "mounts", "moves", "opens", "parses", "passes",
    "pauses", "pins", "plans", "prevents", "projects", "proves", "publishes",
    "pulls", "pushes", "queries", "reads", "records", "redacts", "registers",
    "rejects", "releases", "reloads", "removes", "renders", "replaces", "replays",
    "reports", "requires", "resolves", "restarts", "restores", "restricts",
    "returns", "reviews", "revokes", "rotates", "routes", "runs", "saves",
    "scales", "scans", "seals", "selects", "sends", "separates", "serves", "sets",
    "shows", "signs", "skips", "splits", "stamps", "starts", "stops", "stores",
    "strips", "submits", "swaps", "syncs", "tests", "traces", "tracks", "triggers",
    "updates", "uploads", "uses", "validates", "verifies", "writes",
}

# Irregular past participles common in technical prose.
IRREGULAR_PARTICIPLES = (
    "bound|broken|built|caught|chosen|cut|done|drawn|driven|fed|forbidden|"
    "forgotten|found|frozen|given|held|hidden|hit|kept|known|led|left|let|"
    "lost|made|met|paid|proved|proven|put|read|run|seen|sent|set|shed|shown|"
    "shut|sold|spent|split|spread|struck|taken|taught|thrown|told|understood|"
    "won|written"
)

PASSIVE_ADVERBS = (
    r"(?:(?:not|never|always|also|still|only|strictly|then|just|now|here|both|all|"
    r"already|fully|actually|typically|usually|directly|automatically|deterministically|"
    r"cryptographically|explicitly|independently|atomically|statically|dynamically|"
    r"actively|separately|jointly|mutually|permanently|temporarily|periodically|"
    r"continuously|consistently|uniformly|selectively|conditionally|unconditionally|"
    r"offline|locally|remotely|natively|safely|cleanly|silently|immediately|"
    r"first|later|instead|nevertheless|further|widely|tightly|hard|soft|pre|re)\s+){0,2}"
)

PASSIVE_BY_RE = re.compile(
    rf"\b(?P<aux>is|are|was|were|be|been|being)\s+{PASSIVE_ADVERBS}"
    rf"(?P<verb>[a-z]+(?:ed|en)|{IRREGULAR_PARTICIPLES})\s+by\b",
    re.IGNORECASE,
)

PASSIVE_GENERAL_RE = re.compile(
    rf"\b(?P<aux>is|are|was|were|be|been|being)\s+{PASSIVE_ADVERBS}"
    rf"(?P<verb>[a-z]{{3,}}(?:ed|en)|{IRREGULAR_PARTICIPLES})\b",
    re.IGNORECASE,
)

# Reduced passive constructions ("written by", "swapped atomically by", "run by")
REDUCED_PASSIVE_BY_RE = re.compile(
    r"\b(?P<verb>written|swapped|signed|stored|checked|enforced|verified|routed|"
    r"sealed|managed|evaluated|owned|created|generated|pushed|updated|deleted|"
    r"executed|triggered|approved|rejected|blocked|filtered|pinned|built|issued|"
    r"validated|audited|rendered|compiled|extracted|injected|parsed|loaded|"
    r"mounted|reconciled|provisioned|isolated|confined|run|keyed|sorted)\s+"
    rf"{PASSIVE_ADVERBS}by\b",
    re.IGNORECASE,
)

# Sentence-initial gerund-subject guard: flags sentences starting with an -ing verb
# acting as the grammatical subject (rather than a named actor or noun/adjective).
GERUND_MODIFIER_WHITELIST = {
    "billing", "binding", "blocking", "caching", "drafting", "during", "existing",
    "framing", "governing", "hashing", "hosting", "leading", "logging", "mapping",
    "metering", "missing", "monitoring", "naming", "opening", "parsing", "pending",
    "pinning", "pooling", "remaining", "routing", "scaling", "scanning", "sealing",
    "sibling", "signing", "staging", "standing", "streaming", "testing", "timing",
    "tracing", "tracking", "trailing", "upcoming", "warning", "working",
}

GERUND_START_RE = re.compile(r"^(?:Re-)?([A-Z][a-z]{2,}ing)\b")

# Technical-name gloss pattern: `Term` (short gloss)
GLOSSED_TERM_RE = re.compile(
    r"`([A-Za-z][A-Za-z0-9_./:-]*(?:\s+[A-Za-z0-9_./:-]+){0,3})`\s*\(([^()]{3,60})\)"
)

# Non-participle words ending in -ed/-en that are NOT passive verbs.
NON_PASSIVE_WORDS = {
    "already", "bed", "between", "bleed", "breed", "citizen", "closed", "dozen",
    "eleven", "even", "exceed", "feed", "fifteen", "fourteen", "garden", "golden",
    "green", "happen", "heaven", "hundred", "indeed", "instead", "keen", "kitchen",
    "listen", "naked", "need", "nineteen", "often", "open", "oxygen", "proceed",
    "queen", "red", "sacred", "screen", "seed", "seven", "seventeen", "sixteen",
    "sled", "speed", "succeed", "teen", "ten", "then", "thirteen", "token",
    "united", "when", "wicked", "wooden", "zero",
}

# Hygiene rules scanned on RAW text (including code blocks, tables, inline code).
HYGIENE_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("aws_account_arn", re.compile(r"arn:aws:[a-z0-9-]+:[a-z0-9-]*:\d{12}:")),
    ("aws_account_12digit", re.compile(r"(?<![0-9a-fA-F])\d{12}(?![0-9a-fA-F])")),
    ("macos_users_path", re.compile(r"/Users/")),
    ("windows_users_path", re.compile(r"C:\\Users\\")),
    ("linux_home_path", re.compile(r"/home/[a-zA-Z0-9._-]+/")),
    ("personal_username", re.compile(r"\bjaystary\b", re.IGNORECASE)),
    ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA|AIDA|AROA|AIPA)[0-9A-Z]{16}\b")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (
        "token_secret",
        re.compile(
            r"\b(?:ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}|"
            r"glpat-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|"
            r"sk-ant-[A-Za-z0-9_-]{16,}|sk-[A-Za-z0-9]{24,})\b"
        ),
    ),
    (
        "hardcoded_secret",
        re.compile(
            r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|password|passwd|private[_-]?key)"
            r"\s*[:=]\s*['\"][A-Za-z0-9+/=_-]{12,}['\"]"
        ),
    ),
    (
        "jwt_literal",
        re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    ),
    (
        "ai_attribution",
        re.compile(
            r"(?i)(?:generated by (?:ai|claude|chatgpt|gpt|gemini|copilot|an? llm)|"
            r"written by (?:ai|claude|chatgpt|gpt|gemini|copilot)|"
            r"co-authored-by:.*(?:claude|anthropic|openai|gemini|copilot|bot)|"
            r"\bas an ai\b|\bantigravity\b|\bchatgpt\b|\bclaude\s+\d|\bgpt-[345]\b)"
        ),
    ),
]

# Abbreviations whose trailing period never ends a sentence.
ABBREVS = (
    "Abs", "Art", "Nr", "vs", "e.g", "i.e", "etc", "Fig", "Ch", "Sec",
    "No", "Inc", "St", "Dr", "Rev", "Vol", "Eq", "Ref", "al", "ca", "max", "min",
)


@dataclass
class Issue:
    category: str
    file: str
    line: int
    detail: str
    snippet: str


def github_slug(heading: str) -> str:
    """Approximate GitHub Markdown heading anchor slug."""
    text = re.sub(r"`([^`]*)`", r"\1", heading)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*_~]", "", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    return text


def collect_headings(path: Path) -> set[str]:
    slugs: set[str] = set()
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
    """Remove markdown syntax while preserving readable text and inline code content."""
    # Remove inline images
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    # Replace markdown links [label](url) with label
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    # Strip bold/italic/strikethrough markers
    text = re.sub(r"(\*\*|__|~~)", "", text)
    text = re.sub(r"(?<!\w)\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"\1", text)
    return text


def strip_inline_code(text: str) -> str:
    """Replace inline code spans with placeholder so prose checks skip code literals."""
    return re.sub(r"`[^`]*`", " CODE ", text)


def count_words(sentence: str) -> int:
    clean = strip_markdown_keep_text(sentence)
    clean = clean.replace("`", "")
    tokens = clean.split()
    return sum(1 for tok in tokens if re.search(r"[A-Za-z0-9]", tok))


def split_sentences(text: str) -> List[str]:
    """Split markdown prose into sentences without breaking on code spans, versions, or abbreviations."""
    # Protect inline code spans first so dots inside code never split sentences.
    code_spans: List[str] = []

    def _save_code(m: re.Match[str]) -> str:
        idx = len(code_spans)
        code_spans.append(m.group(0))
        return f"__CODE{idx}__"

    protected = re.sub(r"`[^`]+`", _save_code, text)
    # Replace markdown links [label](url) with label so dots in URLs never split sentences.
    protected = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", protected)

    # Protect decimal/version numbers (e.g., 1.2.3, 18.6, 0.02) and ranges (1..=5)
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", protected)
    protected = re.sub(r"\.\.", "<DOT><DOT>", protected)

    # Protect dotted identifiers/filenames outside code (e.g., ver.di, example.yaml, foo.rs)
    protected = re.sub(
        r"\b([A-Za-z_][A-Za-z0-9_-]*)\.([a-z][A-Za-z0-9_-]*)\b",
        r"\1<DOT>\2",
        protected,
    )

    # Protect common abbreviations (e.g., Art. 17, Abs. 4, Nr. 6, vs., e.g.)
    for ab in ABBREVS:
        esc = re.escape(ab).replace(r"\.", r"\.")
        protected = re.sub(rf"\b{esc}\.(?=\s|$)", ab.replace(".", "<DOT>") + "<DOT>", protected)

    # Split at sentence-ending punctuation followed by whitespace or end of string
    raw_parts = re.split(r"(?<=[.!?])(?:['\"\)\]\*]*)(?:\s+|$)", protected.strip())

    sentences: List[str] = []
    for part in raw_parts:
        s = part.strip()
        if not s:
            continue
        s = s.replace("<DOT>", ".")
        # Restore code spans
        s = re.sub(r"__CODE(\d+)__", lambda m: code_spans[int(m.group(1))], s)
        sentences.append(s)
    return sentences


def is_procedural_item(
    item_text: str,
    is_numbered: bool,
    prev_leadin: str,
) -> bool:
    """Detect whether a bullet or numbered list item is a procedural step (20-word cap)."""
    # Strip optional bold label like **Step 1:** or **Pin the floor:** while preserving backticks
    raw_stripped = item_text.strip()
    after_label_raw = raw_stripped
    m_bold = re.match(r"^\*\*([^*]{1,80}?)(?::\*\*|\*\*:)\s*(.+)$", raw_stripped)
    if m_bold:
        label_clean = m_bold.group(1).strip()
        if not label_clean.startswith("`"):
            label_first = re.sub(r"[^A-Za-z]", "", label_clean.split()[0]).lower() if label_clean.split() else ""
            if label_first in IMPERATIVE_VERBS:
                return True
        after_label_raw = m_bold.group(2).strip()

    # If the clause starts with an inline code identifier (e.g. `Connect Portal`), it is not an imperative verb
    if not after_label_raw.startswith("`"):
        first_tok = strip_markdown_keep_text(after_label_raw).strip().split()[0] if after_label_raw.strip() else ""
        first_word = re.sub(r"[^A-Za-z]", "", first_tok).lower()
        if first_word in IMPERATIVE_VERBS:
            return True

    if is_numbered and PROCEDURAL_LEADIN_RE.search(prev_leadin):
        return True
    return False


def load_glossary_names(book_root: Path) -> set[str]:
    """Load registered Technical Names and identifier families from Appendix A."""
    glossary = book_root / "chapters" / "appendix-a-glossary.md"
    names: set[str] = set()
    if not glossary.exists():
        return names
    for line in glossary.read_text(encoding="utf-8").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells:
            continue
        col0 = cells[0]
        # Extract all backticked names from column 0
        for m in re.finditer(r"`([^`]+)`", col0):
            raw = m.group(1).strip()
            names.add(raw)
            names.add(raw.lower())
            # Also register singular/base forms before ranges (e.g. "Store 1" from "Store 1–Store 3")
            if "–" in raw:
                for part in raw.split("–"):
                    p = part.strip()
                    if p:
                        names.add(p)
                        names.add(p.lower())
        # Also extract slash/range prefixes in col0 like `Slot A` / `Slot B1` / `Slot B2`
        if "Store 1" in col0:
            for k in ("Store 1", "Store 2", "Store 3"):
                names.add(k)
                names.add(k.lower())
        if "Parser Level 0" in col0:
            for k in ("Parser Level 0", "Parser Level 1", "Parser Level 2"):
                names.add(k)
                names.add(k.lower())
        if "Template Band A" in col0:
            for k in ("Template Band A", "Template Band B", "Template Band C", "Band A", "Band B", "Band C"):
                names.add(k)
                names.add(k.lower())
        if "Parity Check D1" in col0:
            for k in ("Parity Check D1", "Parity Check D3", "Parity Check D4"):
                names.add(k)
                names.add(k.lower())
        if "Verification Level 1" in col0:
            for k in (f"Verification Level {i}" for i in range(1, 6)):
                names.add(k)
                names.add(k.lower())
        if "Tier 1" in col0:
            for k in ("Tier", "Tier 1", "Tier 2", "Tier 3", "Tier 4"):
                names.add(k)
                names.add(k.lower())
    # Also include Appendix A prose-introduced German/schema domain terms (gesetz/tarif/betrieb/vertrag, etc.)
    for extra in (
        "gesetz", "tarif", "betrieb", "vertrag", "oeffentlich", "intern", "vertraulich",
        "besonders", "PG18", "S3 WORM", "RFC 9943", "RFC 9942", "RFC 8693", "RFC 9728",
        "RFC 6962", "RFC 7523", "RFC 9110", "TLS 1.3", "X.509-SVID", "SVID", "JWT",
        "Besitzstand", "betriebsrat", "EKS", "RDS", "KMS", "ECR", "OPA", "OCI", "SBOM",
        "CSP", "COOP", "COEP", "CORP", "RBAC", "PVC", "PVCs", "CNI", "IMDS", "IMDSv2",
        "PTY", "PTYs", "WSS", "OTLP", "JWKS", "API", "SQL", "AST", "DDL", "CTE", "SCC",
        "OCR", "PDF", "XML", "YAML", "JSON", "JSONL", "CSV", "PNG", "HMAC", "AEAD",
        "SHA-256", "Ed25519", "ML-DSA-44", "FIPS 204", "WCAG AA", "SPA", "CLI", "UI",
        "RLS", "URL", "URI", "HTTP", "HTTPS", "TCP", "UDP", "DNS", "TLS", "CA", "PKI",
    ):
        names.add(extra)
        names.add(extra.lower())
    return names


def lint_file(
    path: Path,
    all_headings: Dict[Path, set[str]],
    glossary_names: Optional[set[str]] = None,
) -> List[Issue]:
    issues: List[Issue] = []
    rel = str(path.relative_to(BOOK_ROOT))
    raw_text = path.read_text(encoding="utf-8")
    lines = raw_text.splitlines()

    # --- 5. Hygiene check on EVERY raw line (no exemptions) ---
    for lineno, line in enumerate(lines, 1):
        for rule_name, pat in HYGIENE_PATTERNS:
            for m in pat.finditer(line):
                issues.append(
                    Issue(
                        category="hygiene",
                        file=rel,
                        line=lineno,
                        detail=f"Hygiene violation ({rule_name}): {m.group(0)!r}",
                        snippet=line.strip()[:140],
                    )
                )

    # --- 4. Links & image references (outside fenced code blocks) ---
    in_fence = False
    for lineno, line in enumerate(lines, 1):
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        # Standard markdown links and images
        for m in re.finditer(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", line):
            is_img, label, target = m.group(1) == "!", m.group(2), m.group(3)
            if re.match(r"^(?:https?|mailto):", target, re.IGNORECASE):
                continue
            if target.startswith("#"):
                anchor = target[1:]
                if anchor not in all_headings.get(path.resolve(), set()):
                    issues.append(
                        Issue(
                            category="broken_link",
                            file=rel,
                            line=lineno,
                            detail=f"Broken same-file anchor: {target}",
                            snippet=line.strip()[:140],
                        )
                    )
                continue
            file_part, _, anchor = target.partition("#")
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                kind = "Missing image asset" if is_img else "Broken internal link"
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
                if anchor not in all_headings.get(resolved, set()):
                    issues.append(
                        Issue(
                            category="broken_link",
                            file=rel,
                            line=lineno,
                            detail=f"Broken target anchor: {target}",
                            snippet=line.strip()[:140],
                        )
                    )

        # Backticked references to assets/fig-*.svg or ../assets/fig-*.svg or chapters/*.md
        for m in re.finditer(r"`((?:\.\./)?(?:assets/fig-[^`]+\.svg|chapters/[^`]+\.md))`", line):
            ref = m.group(1)
            resolved = (path.parent / ref).resolve()
            if not resolved.exists():
                issues.append(
                    Issue(
                        category="broken_link",
                        file=rel,
                        line=lineno,
                        detail=f"Missing referenced asset/chapter path: {ref}",
                        snippet=line.strip()[:140],
                    )
                )

    # --- 1, 2, 3: Structural Markdown parse for sentences, passive voice, banned words ---
    in_fence = False
    para_lines: List[Tuple[int, str]] = []
    prev_nonempty_para = ""

    def flush_paragraph() -> None:
        nonlocal para_lines, prev_nonempty_para
        if not para_lines:
            return
        start_line = para_lines[0][0]
        joined = " ".join(s.strip() for _, s in para_lines)
        prev_nonempty_para = joined
        para_lines = []

        # Ignore figure caption lines (*Figure ...* or _Figure ..._) and pure image lines
        if re.match(r"^\s*!\[", joined):
            return
        if re.match(r"^\s*[\*_]Figure\b.*[\*_]\s*$", joined):
            return

        check_block(joined, start_line, limit=25, kind="descriptive", check_length=True)

    def check_block(
        text: str,
        lineno: int,
        limit: int,
        kind: str,
        check_length: bool,
        check_whole_step: bool = False,
        check_subjectless: bool = False,
    ) -> None:
        # Check sentences for length and gerund subjects
        if check_length:
            if check_whole_step:
                whole_wc = count_words(text)
                if whole_wc > limit:
                    issues.append(
                        Issue(
                            category="sentence_length",
                            file=rel,
                            line=lineno,
                            detail=f"{kind} full step has {whole_wc} words (limit {limit})",
                            snippet=text[:150],
                        )
                    )
            for sent in split_sentences(text):
                wc = count_words(sent)
                if wc > limit:
                    issues.append(
                        Issue(
                            category="sentence_length",
                            file=rel,
                            line=lineno,
                            detail=f"{kind} sentence has {wc} words (limit {limit})",
                            snippet=sent[:150],
                        )
                    )
                # Sentence-initial gerund subject check (skip bold bullet label prefix)
                s_check = sent.strip()
                m_lbl = re.match(r"^\*\*[^*]{1,90}?(?::\*\*|\*\*:)\s*(.+)$", s_check)
                if m_lbl:
                    s_check = m_lbl.group(1).strip()
                s_plain = strip_markdown_keep_text(s_check).strip()
                gm = GERUND_START_RE.match(s_plain)
                if gm:
                    gword = gm.group(1).lower()
                    # Exempt known modifier nouns/adjectives and participial clause openers ("Using X, Actor ...")
                    if gword not in GERUND_MODIFIER_WHITELIST and not re.match(
                        r"^(?:Re-)?[A-Z][a-z]+ing\b[^.]{1,50},\s", s_plain
                    ):
                        issues.append(
                            Issue(
                                category="missing_actor",
                                file=rel,
                                line=lineno,
                                detail=f"Gerund-subject sentence starts with {gm.group(0)!r}",
                                snippet=sent[:150],
                            )
                        )

        if check_subjectless:
            raw_s = text.strip()
            m_bold = re.match(r"^\*\*[^*]{1,90}?(?::\*\*|\*\*:)\s*(.+)$", raw_s)
            body_s = m_bold.group(1).strip() if m_bold else raw_s
            if body_s and not body_s.startswith("`"):
                toks = strip_markdown_keep_text(body_s).strip().split()
                first_w = re.sub(r"[^A-Za-z]", "", toks[0]).lower() if toks else ""
                if first_w in SUBJECTLESS_3SG_VERBS:
                    issues.append(
                        Issue(
                            category="missing_actor",
                            file=rel,
                            line=lineno,
                            detail=f"Subjectless bullet begins with 3rd-person verb: {toks[0]!r}",
                            snippet=text[:150],
                        )
                    )

        # Prose text with inline code stripped for passive voice and banned word checks
        prose = strip_inline_code(strip_markdown_keep_text(text))

        # Prose semicolon splice check (outside inline code, tables, and headings)
        if kind in {"descriptive", "descriptive-bullet", "numbered-item", "procedural", "blockquote"}:
            prose_no_parens = re.sub(r"\([^()]*\)", " ", prose)
            if ";" in prose_no_parens:
                issues.append(
                    Issue(
                        category="semicolon_splice",
                        file=rel,
                        line=lineno,
                        detail="Semicolon splice in prose (use separate sentences)",
                        snippet=text[:150],
                    )
                )

        # Banned non-STE100 words
        for word_name, pat in BANNED_PATTERNS:
            for m in pat.finditer(prose):
                issues.append(
                    Issue(
                        category="banned_word",
                        file=rel,
                        line=lineno,
                        detail=f"Banned non-STE100 term ({word_name}): {m.group(0)!r}",
                        snippet=text[:150],
                    )
                )

        # Passive voice checks
        reported_spans: List[Tuple[int, int]] = []
        for m in PASSIVE_BY_RE.finditer(prose):
            verb = m.group("verb").lower()
            if verb in NON_PASSIVE_WORDS:
                continue
            reported_spans.append(m.span())
            issues.append(
                Issue(
                    category="passive_voice",
                    file=rel,
                    line=lineno,
                    detail=f"Passive voice (by-agent): {m.group(0)!r}",
                    snippet=text[:150],
                )
            )

        for m in PASSIVE_GENERAL_RE.finditer(prose):
            if any(a <= m.start() < b for a, b in reported_spans):
                continue
            verb = m.group("verb").lower()
            if verb in NON_PASSIVE_WORDS:
                continue
            reported_spans.append(m.span())
            issues.append(
                Issue(
                    category="passive_voice",
                    file=rel,
                    line=lineno,
                    detail=f"Passive voice: {m.group(0)!r}",
                    snippet=text[:150],
                )
            )

        for m in REDUCED_PASSIVE_BY_RE.finditer(prose):
            if any(a <= m.start() < b for a, b in reported_spans):
                continue
            issues.append(
                Issue(
                    category="passive_voice",
                    file=rel,
                    line=lineno,
                    detail=f"Reduced passive (by-agent): {m.group(0)!r}",
                    snippet=text[:150],
                )
            )

        # Technical-name registration check for plain-English glosses outside Appendix A/B
        if (
            glossary_names
            and not rel.endswith("appendix-a-glossary.md")
            and not rel.endswith("appendix-b-reference-matrix.md")
            and kind in {"descriptive", "descriptive-bullet", "numbered-item", "procedural", "blockquote"}
        ):
            for gm in GLOSSED_TERM_RE.finditer(text):
                term = gm.group(1).strip()
                gloss = gm.group(2).strip()
                # Skip code paths, file extensions, versions/metrics, code/license annotations
                if any(ch in term for ch in ("/", ".", ":", "(", "=", "*")):
                    continue
                if "`" in gloss:
                    continue
                if gloss in {"MIT", "Apache-2.0", "GPL-2.0", "UTC"}:
                    continue
                if re.match(r"^(?:v?\d|0x|>=|<=|RFC\s)", term):
                    continue
                if re.match(
                    r"^(?:v?\d|\d|see |source |prop|proposal|def\.|default|unverified|pending|optional|"
                    r"not yet|plus |excl|incl|both |all |zero |exact |one |two |three |four |five |"
                    r"six |seven |eight |nine |ten |up to |at |or |and |e\.g\.|i\.e\.|in |on |for |with |from )",
                    gloss,
                    re.IGNORECASE,
                ):
                    continue
                # Check capitalized or multi-word Technical Names against glossary registry
                if re.match(r"^[A-Z]", term):
                    if term not in glossary_names and term.lower() not in glossary_names:
                        # Skip identifier families matched by prefix in A.8
                        if re.match(
                            r"^(?:HIGH|CRIT|PF|OD-[A-Z]+|Adm-A|Auth-A|Plan-C|Ledger-L|NC|NS|UX|GO|AK-SIM|INV|"
                            r"Rule-|Wave |Mode |RiskClass |Store |Tier |Slot |Template Band |Parser Level |"
                            r"Parity Check |Verification Level |A-OB|W\d|K\d|U\d|D\d|C\d|H\d|N\d|O\d|X\d|E\d|F\d|I\d|P\d|R\d|T-)",
                            term,
                        ):
                            continue
                        issues.append(
                            Issue(
                                category="unregistered_term",
                                file=rel,
                                line=lineno,
                                detail=f"Glossed Technical Name not registered in Appendix A: {term!r} ({gloss})",
                                snippet=text[:150],
                            )
                        )

    i = 0
    n = len(lines)
    while i < n:
        lineno = i + 1
        line = lines[i]

        if re.match(r"^\s*```", line):
            flush_paragraph()
            in_fence = not in_fence
            i += 1
            continue
        if in_fence:
            i += 1
            continue

        stripped = line.strip()

        # Blank line or horizontal rule
        if not stripped or re.match(r"^(?:---+|\*\*\*+|___+)$", stripped):
            flush_paragraph()
            i += 1
            continue

        # Headings: ignore sentence length, still check banned words & passive voice
        if re.match(r"^#{1,6}\s+", stripped):
            flush_paragraph()
            heading_text = re.sub(r"^#{1,6}\s+", "", stripped)
            check_block(heading_text, lineno, limit=25, kind="heading", check_length=False)
            prev_nonempty_para = heading_text
            i += 1
            continue

        # Tables: ignore sentence length per rule 1, still check banned words, passive voice,
        # and <=20-word glossary definitions in Appendix A.
        if stripped.startswith("|"):
            flush_paragraph()
            # Skip separator rows |---|---|
            if not re.match(r"^\|[\s:\-|]+\|$", stripped):
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                for cell in cells:
                    if cell:
                        check_block(cell, lineno, limit=25, kind="table", check_length=False)
                if rel.endswith("appendix-a-glossary.md") and len(cells) >= 3:
                    header_cells = {c.lower() for c in cells}
                    if "definition" not in " ".join(header_cells) and "canonical gloss" not in " ".join(header_cells):
                        # In A.2..A.7 tables, column 3 (index 2 in 4-col tables, or index 1 in 2-col? Check "This ")
                        for c_idx, cell in enumerate(cells):
                            if c_idx >= 1 and cell.startswith("This "):
                                wc = count_words(cell)
                                if wc > 20:
                                    issues.append(
                                        Issue(
                                            category="sentence_length",
                                            file=rel,
                                            line=lineno,
                                            detail=f"glossary definition has {wc} words (limit 20)",
                                            snippet=cell[:150],
                                        )
                                    )
            i += 1
            continue

        # Image lines and standalone italic figure captions
        if re.match(r"^!\[", stripped) or re.match(r"^[\*_]Figure\b.*[\*_]$", stripped):
            flush_paragraph()
            i += 1
            continue

        # Blockquote lines: strip leading '>' and handle lists or text inside
        bq_match = re.match(r"^>\s?(.*)$", stripped)
        if bq_match:
            flush_paragraph()
            inner = bq_match.group(1).strip()
            if not inner or re.match(r"^\*\*What This Chapter Covers\*\*$", inner):
                i += 1
                continue
            li_m = re.match(r"^(?:(\d+)\.|([-*+]))\s+(.*)$", inner)
            if li_m:
                item_text = li_m.group(3)
                is_num = li_m.group(1) is not None
                proc = is_procedural_item(item_text, is_num, prev_nonempty_para)
                check_block(
                    item_text,
                    lineno,
                    limit=20 if proc else 25,
                    kind="procedural" if proc else "descriptive-bullet",
                    check_length=True,
                    check_whole_step=proc and is_num,
                    check_subjectless=not proc,
                )
            else:
                check_block(inner, lineno, limit=25, kind="blockquote", check_length=True)
            i += 1
            continue

        # List items (numbered or bullet) with optional indented continuation lines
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
                # Indented continuation line
                if len(nxt) - len(nxt.lstrip()) > indent:
                    item_parts.append(nxt.strip())
                    j += 1
                else:
                    break
            item_text = " ".join(item_parts)
            proc = is_procedural_item(item_text, is_num, prev_nonempty_para)
            check_block(
                item_text,
                lineno,
                limit=20 if proc else 25,
                kind="procedural" if proc else ("numbered-item" if is_num else "descriptive-bullet"),
                check_length=True,
                check_whole_step=proc and is_num,
                check_subjectless=not proc,
            )
            i = j
            continue

        # Regular paragraph line
        para_lines.append((lineno, stripped))
        i += 1

    flush_paragraph()
    return issues


def lint_svg_file(path: Path, book_root: Path) -> List[Issue]:
    issues: List[Issue] = []
    rel = str(path.relative_to(book_root))
    raw_text = path.read_text(encoding="utf-8")

    # Hygiene check on raw SVG
    for lineno, line in enumerate(raw_text.splitlines(), 1):
        for rule_name, pat in HYGIENE_PATTERNS:
            for m in pat.finditer(line):
                issues.append(
                    Issue(
                        category="hygiene",
                        file=rel,
                        line=lineno,
                        detail=f"Hygiene violation ({rule_name}): {m.group(0)!r}",
                        snippet=line.strip()[:140],
                    )
                )

    # Parse SVG XML and lint <text>, <tspan>, <title>, <desc> for banned STE100 terms
    try:
        root = ET.fromstring(raw_text)
    except ET.ParseError as exc:
        issues.append(
            Issue(
                category="svg_xml",
                file=rel,
                line=1,
                detail=f"Invalid SVG XML: {exc}",
                snippet="",
            )
        )
        return issues

    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        # Only inspect text/title/desc (not child tspan) because itertext() already includes tspan text.
        if tag in {"text", "title", "desc"}:
            txt = " ".join(part.strip() for part in elem.itertext() if part.strip())
            if not txt:
                continue
            for word_name, pat in BANNED_PATTERNS:
                for m in pat.finditer(txt):
                    issues.append(
                        Issue(
                            category="banned_word",
                            file=rel,
                            line=0,
                            detail=f"Banned non-STE100 term in SVG <{tag}> ({word_name}): {m.group(0)!r}",
                            snippet=txt[:150],
                        )
                    )
            svg_passive_spans: List[Tuple[int, int]] = []
            for m in PASSIVE_BY_RE.finditer(txt):
                if m.group("verb").lower() not in NON_PASSIVE_WORDS:
                    svg_passive_spans.append(m.span())
                    issues.append(
                        Issue(
                            category="passive_voice",
                            file=rel,
                            line=0,
                            detail=f"Passive voice in SVG <{tag}>: {m.group(0)!r}",
                            snippet=txt[:150],
                        )
                    )
            for m in REDUCED_PASSIVE_BY_RE.finditer(txt):
                if any(a <= m.start() < b for a, b in svg_passive_spans):
                    continue
                issues.append(
                    Issue(
                        category="passive_voice",
                        file=rel,
                        line=0,
                        detail=f"Reduced passive in SVG <{tag}>: {m.group(0)!r}",
                        snippet=txt[:150],
                    )
                )
    return issues


def run_audit(book_root: Path) -> Dict[str, object]:
    files = [book_root / "README.md"] + sorted(
        Path(p) for p in glob.glob(str(book_root / "chapters" / "*.md"))
    )
    assets_dir = book_root / "assets"
    svg_paths = sorted(assets_dir.glob("fig-*.svg")) if assets_dir.exists() else []
    all_headings = {f.resolve(): collect_headings(f) for f in files if f.exists()}
    glossary_names = load_glossary_names(book_root)

    all_issues: List[Issue] = []
    for f in files:
        if f.exists():
            all_issues.extend(lint_file(f, all_headings, glossary_names))
    for sp in svg_paths:
        all_issues.extend(lint_svg_file(sp, book_root))

    by_category: Dict[str, int] = {
        "sentence_length": 0,
        "passive_voice": 0,
        "banned_word": 0,
        "missing_actor": 0,
        "semicolon_splice": 0,
        "unregistered_term": 0,
        "broken_link": 0,
        "hygiene": 0,
        "svg_xml": 0,
    }
    by_file: Dict[str, Dict[str, int]] = {}
    for f in files + svg_paths:
        rel = str(f.relative_to(book_root))
        by_file[rel] = {k: 0 for k in by_category}

    for iss in all_issues:
        by_category[iss.category] = by_category.get(iss.category, 0) + 1
        by_file[iss.file][iss.category] += 1

    # Also verify all assets/fig-*.svg exist and are referenced
    svg_files = sorted(p.name for p in svg_paths)
    referenced_svgs: set[str] = set()
    for f in files:
        if f.exists():
            for m in re.finditer(r"fig-[a-z0-9-]+\.svg", f.read_text(encoding="utf-8")):
                referenced_svgs.add(m.group(0))
    orphan_svgs = sorted(set(svg_files) - referenced_svgs)

    return {
        "files_checked": len(files) + len(svg_paths),
        "total_issues": len(all_issues),
        "counts_by_category": by_category,
        "counts_by_file": by_file,
        "orphan_svgs": orphan_svgs,
        "issues": [asdict(iss) for iss in all_issues],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="ASD-STE100 & hygiene linter")
    parser.add_argument("--root", type=Path, default=BOOK_ROOT)
    parser.add_argument("--json", action="store_true", help="Print full JSON report")
    parser.add_argument("--summary", action="store_true", help="Print JSON summary only")
    parser.add_argument("--file", type=str, default=None, help="Filter output to matching relative path")
    parser.add_argument("--category", type=str, default=None, help="Filter output to category")
    args = parser.parse_args()

    report = run_audit(args.root)

    if args.json:
        print(json.dumps(report, indent=2))
    elif args.summary:
        summary = {k: v for k, v in report.items() if k != "issues"}
        print(json.dumps(summary, indent=2))
    else:
        print(f"Files checked: {report['files_checked']}")
        print(f"Total issues:  {report['total_issues']}")
        print("By category:", json.dumps(report["counts_by_category"]))
        if report["orphan_svgs"]:
            print("Orphan SVGs:", report["orphan_svgs"])
        print()
        for iss in report["issues"]:
            if args.file and args.file not in iss["file"]:
                continue
            if args.category and iss["category"] != args.category:
                continue
            print(f"[{iss['category']}] {iss['file']}:{iss['line']} — {iss['detail']}")
            print(f"    {iss['snippet']}")

    return 0 if report["total_issues"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
