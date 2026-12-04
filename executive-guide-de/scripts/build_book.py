#!/usr/bin/env python3
"""Kompiliert den eigenständigen HTML- und druckfertigen A4-PDF-Praxisleitfaden.

Ohne Netzaufrufe. Nutzt ausschließlich die Python-Standardbibliothek und lokal
installiertes markdown_it. Löst alle Pfade relativ zum Stammverzeichnis des
Leitfadens auf.

Verwendung:
    python3 build_book.py            # eigenständige HTML-Ausgabe bauen
    python3 build_book.py --pdf      # HTML-Ausgabe + A4-Druck-PDF bauen
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import pathlib
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from markdown_it import MarkdownIt

BOOK_DIR = pathlib.Path(__file__).resolve().parent.parent
CHAPTERS_DIR = BOOK_DIR / "chapters"
ASSETS_DIR = BOOK_DIR / "assets"
DIST_DIR = BOOK_DIR / "dist"
HTML_OUT = DIST_DIR / "nexus-leitfaden-po-geschaeftsfuehrung.html"
PDF_OUT = DIST_DIR / "nexus-leitfaden-po-geschaeftsfuehrung.pdf"
CHROME_BIN = pathlib.Path(
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
)


@dataclass
class DocSpec:
    doc_id: str
    filename: str
    path: pathlib.Path
    kind: str  # "front", "chapter", "appendix"
    part_label: str
    short_label: str
    running_title: str


def get_book_specs() -> List[DocSpec]:
    return [
        DocSpec(
            doc_id="front-matter",
            filename="README.md",
            path=BOOK_DIR / "README.md",
            kind="front",
            part_label="Einführung & Übersicht",
            short_label="Vorwort, Lese-Pfade & Inhalt",
            running_title="Vorwort, Lese-Pfade & Inhaltsverzeichnis",
        ),
        DocSpec(
            doc_id="ch-01",
            filename="01-was-nexus-ist.md",
            path=CHAPTERS_DIR / "01-was-nexus-ist.md",
            kind="chapter",
            part_label="Teil I · Grundidee, algorithmisches Denken & Lebenszyklus",
            short_label="01 · Was Nexus ist",
            running_title="Kapitel 01 · Was Nexus ist — und was es bewusst nicht ist",
        ),
        DocSpec(
            doc_id="ch-02",
            filename="02-prozesse-algorithmisch-denken.md",
            path=CHAPTERS_DIR / "02-prozesse-algorithmisch-denken.md",
            kind="chapter",
            part_label="Teil I · Grundidee, algorithmisches Denken & Lebenszyklus",
            short_label="02 · Prozesse algorithmisch denken",
            running_title="Kapitel 02 · Was es bedeutet, Prozesse algorithmisch zu denken",
        ),
        DocSpec(
            doc_id="ch-03",
            filename="03-lebenszyklus-kontrolle-beweis.md",
            path=CHAPTERS_DIR / "03-lebenszyklus-kontrolle-beweis.md",
            kind="chapter",
            part_label="Teil I · Grundidee, algorithmisches Denken & Lebenszyklus",
            short_label="03 · Lebenszyklus, Prüftor & Beweis",
            running_title="Kapitel 03 · Lebenszyklus, Prüftor und Beweiskraft",
        ),
        DocSpec(
            doc_id="ch-04",
            filename="04-faehigkeiten-modi-kosten.md",
            path=CHAPTERS_DIR / "04-faehigkeiten-modi-kosten.md",
            kind="chapter",
            part_label="Teil II · Fähigkeiten, Normen & Zusammenarbeit",
            short_label="04 · Fähigkeiten, Modi & Kosten",
            running_title="Kapitel 04 · Von der Fachanforderung zur geprüften Fähigkeit",
        ),
        DocSpec(
            doc_id="ch-05",
            filename="05-normen-gesetze-tarife.md",
            path=CHAPTERS_DIR / "05-normen-gesetze-tarife.md",
            kind="chapter",
            part_label="Teil II · Fähigkeiten, Normen & Zusammenarbeit",
            short_label="05 · Normen, Gesetze & Tarife",
            running_title="Kapitel 05 · Gesetze, Tarife und Betriebsvereinbarungen (Normen)",
        ),
        DocSpec(
            doc_id="ch-06",
            filename="06-mensch-und-ki-oberflaechen.md",
            path=CHAPTERS_DIR / "06-mensch-und-ki-oberflaechen.md",
            kind="chapter",
            part_label="Teil II · Fähigkeiten, Normen & Zusammenarbeit",
            short_label="06 · Mensch & KI (Work in Progress)",
            running_title="Kapitel 06 · Wie Menschen und KI zusammenarbeiten (UX — WIP)",
        ),
        DocSpec(
            doc_id="ch-07",
            filename="07-datenschutz-trennung-reifegrad.md",
            path=CHAPTERS_DIR / "07-datenschutz-trennung-reifegrad.md",
            kind="chapter",
            part_label="Teil III · Datenschutz, Berechtigungskonzept & Praxisleitfaden",
            short_label="07 · Datenschutz, Rechte & Reifegrad",
            running_title="Kapitel 07 · Datenschutz, Berechtigungskonzept und Reifegrad",
        ),
        DocSpec(
            doc_id="ch-08",
            filename="08-praxisleitfaden-po-und-fuehrung.md",
            path=CHAPTERS_DIR / "08-praxisleitfaden-po-und-fuehrung.md",
            kind="chapter",
            part_label="Teil III · Datenschutz, Berechtigungskonzept & Praxisleitfaden",
            short_label="08 · Praxisleitfaden PO & Führung",
            running_title="Kapitel 08 · Praxisleitfaden für Product Owner und Geschäftsführung",
        ),
        DocSpec(
            doc_id="anhang-glossar",
            filename="anhang-glossar.md",
            path=CHAPTERS_DIR / "anhang-glossar.md",
            kind="appendix",
            part_label="Anhang · Verbindliches Fach-Glossar",
            short_label="Anhang · Verbindliches Fach-Glossar",
            running_title="Anhang · Verbindliches Fach-Glossar (Deutsch & Nexus-Begriffe)",
        ),
    ]


def format_de_int(value: int) -> str:
    """Formatiert Ganzzahlen mit deutschem Tausenderpunkt (z. B. 17.492)."""
    return f"{value:,}".replace(",", ".")


def github_slug(text: str) -> str:
    """Erzeugt deterministische GitHub-Anker-Slugs inkl. deutscher Umlaute."""
    plain = re.sub(r"<[^>]+>", "", text)
    plain = html_lib.unescape(plain)
    plain = plain.replace("`", "")
    plain = plain.strip().lower()
    plain = re.sub(r"\s+", "-", plain)
    plain = re.sub(r"[^a-z0-9\u00c0-\u024f\-_]", "", plain)
    return plain


def scope_css_block(css_text: str, scope_id: str) -> str:
    """Kapselt alle CSS-Selektoren in einem SVG-<style>-Block unter #<scope_id>."""
    out_rules: List[str] = []
    cleaned = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", cleaned, flags=re.S):
        raw_sel = match.group(1).strip()
        body = match.group(2).strip()
        if not raw_sel or not body:
            continue
        if raw_sel.startswith("@"):
            out_rules.append(f"{raw_sel} {{ {body} }}")
            continue
        scoped_parts = []
        for part in raw_sel.split(","):
            s = part.strip()
            if not s:
                continue
            if s == "svg":
                scoped_parts.append(f"#{scope_id}")
            elif s.startswith("svg "):
                scoped_parts.append(f"#{scope_id} {s[4:].strip()}")
            else:
                scoped_parts.append(f"#{scope_id} {s}")
        if scoped_parts:
            out_rules.append(f"{', '.join(scoped_parts)} {{ {body} }}")
    return "\n      ".join(out_rules)


def load_and_scope_svg(svg_path: pathlib.Path, fig_num: str, alt_text: str) -> str:
    """Bettet eine SVG-Datei inline mit isolierten IDs und gekapseltem CSS ein."""
    raw = svg_path.read_text(encoding="utf-8")
    raw = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", raw, flags=re.S)
    svg_start = raw.find("<svg")
    if svg_start == -1:
        raise ValueError(f"Fehlendes <svg>-Wurzelelement in {svg_path}")
    raw = raw[svg_start:].strip()

    scope_id = f"svg-fig-{fig_num}"
    id_prefix = f"fig{fig_num}-"

    open_match = re.match(r"<svg\b([^>]*)>", raw, flags=re.S)
    if not open_match:
        raise ValueError(f"Fehlerhafter <svg>-Tag in {svg_path}")
    open_attrs = open_match.group(1)
    inner = raw[open_match.end() :]

    internal_ids = set(re.findall(r'\bid="([^"]+)"', inner))

    if internal_ids:
        def repl_id(m: re.Match) -> str:
            val = m.group(1)
            return f'id="{id_prefix}{val}"'

        inner = re.sub(r'\bid="([^"]+)"', repl_id, inner)

        def repl_url(m: re.Match) -> str:
            ref = m.group(1)
            if ref in internal_ids:
                return f"url(#{id_prefix}{ref})"
            return m.group(0)

        inner = re.sub(r"url\(#([^)\s'\"]+)\)", repl_url, inner)

        def repl_href(m: re.Match) -> str:
            attr = m.group(1)
            ref = m.group(2)
            if ref in internal_ids:
                return f'{attr}="#{id_prefix}{ref}"'
            return m.group(0)

        inner = re.sub(r'((?:xlink:)?href)="#([^"]+)"', repl_href, inner)

        def repl_aria(m: re.Match) -> str:
            attr = m.group(1)
            tokens = m.group(2).split()
            mapped = [
                f"{id_prefix}{t}" if t in internal_ids else t for t in tokens
            ]
            return f'{attr}="{" ".join(mapped)}"'

        inner = re.sub(
            r'(aria-(?:labelledby|describedby))="([^"]+)"', repl_aria, inner
        )

    def repl_style(m: re.Match) -> str:
        scoped = scope_css_block(m.group(1), scope_id)
        return f"<style>\n      {scoped}\n    </style>"

    inner = re.sub(r"<style[^>]*>(.*?)</style>", repl_style, inner, flags=re.S)

    vb_match = re.search(r'\bviewBox="([^"]+)"', open_attrs)
    w_match = re.search(r'\bwidth="([^"]+)"', open_attrs)
    h_match = re.search(r'\bheight="([^"]+)"', open_attrs)
    viewbox = vb_match.group(1) if vb_match else (
        f"0 0 {w_match.group(1) if w_match else '1200'} {h_match.group(1) if h_match else '680'}"
    )
    aria_label = html_lib.escape(alt_text, quote=True)
    new_open = (
        f'<svg id="{scope_id}" class="embedded-diagram" '
        f'xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" '
        f'preserveAspectRatio="xMidYMid meet" role="img" aria-label="{aria_label}">'
    )
    return new_open + inner


def create_markdown_parser() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": False, "typographer": False})
    md.enable("table")
    md.enable("strikethrough")
    return md


def rewrite_links(
    rendered_html: str, filename_to_doc_id: Dict[str, str]
) -> str:
    """Wandelt interne Markdown- und SVG-Links in Einzeldatei-Anker um.

    Querverweise auf das englischsprachige Architekturhandbuch (architecture-book)
    werden in sauber formatierte Referenzen ohne tote relative Dateipfade überführt.
    """
    # 1. Verweise auf architecture-book in typografische Referenz-Spans umwandeln
    def repl_cross_book(m: re.Match) -> str:
        href = html_lib.unescape(m.group(1))
        label = m.group(2)
        clean_ref = re.sub(r"^(?:\.\./)+", "", href)
        title = html_lib.escape(
            f"Siehe englischsprachiges Architekturhandbuch ({clean_ref})",
            quote=True,
        )
        return f'<span class="cross-book-ref" title="{title}">{label}</span>'

    rendered_html = re.sub(
        r'<a\s+href="([^"]*architecture-book[^"]*)"[^>]*>(.*?)</a>',
        repl_cross_book,
        rendered_html,
        flags=re.S,
    )

    # 2. Relative interne .md- und assets/fig-*.svg-Links auf interne Anker umschreiben
    def repl_href(m: re.Match) -> str:
        href = m.group(1)
        if href.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
        svg_m = re.search(r"fig-(\d{2})[^/]*\.svg$", href)
        if svg_m:
            return f'href="#fig-{svg_m.group(1)}"'
        if ".md" in href:
            file_part, _, frag = href.partition("#")
            base_name = pathlib.Path(file_part).name
            if frag:
                return f'href="#{frag}"'
            if base_name in filename_to_doc_id:
                return f'href="#{filename_to_doc_id[base_name]}"'
        return m.group(0)

    return re.sub(r'href="([^"]+)"', repl_href, rendered_html)


def enhance_list_of_figures(front_html: str) -> str:
    """Verlinkt Abbildung 1..7 im Abbildungsverzeichnis direkt zu den Grafiken."""
    def repl_fig_cell(m: re.Match) -> str:
        num_str = m.group(1)
        fig_id = f"fig-{int(num_str):02d}"
        return f'<td><a class="fig-ref-link" href="#{fig_id}">Abbildung {num_str}</a></td>'

    return re.sub(r"<td>Abbildung\s+(\d{1,2})</td>", repl_fig_cell, front_html)


def render_document(
    spec: DocSpec,
    md: MarkdownIt,
    filename_to_doc_id: Dict[str, str],
    used_ids: set,
    embedded_figures: List[Dict[str, str]],
) -> Tuple[str, str, List[Tuple[str, str]], int]:
    """Rendert eine Markdown-Datei in druck- und bildschirmtaugliches HTML."""
    raw_md = spec.path.read_text(encoding="utf-8")
    word_count = len(raw_md.split())

    h1_match = re.match(r"^#\s+(.+?)\s*\n+", raw_md)
    h1_title = h1_match.group(1).strip() if h1_match else spec.short_label
    body_md = raw_md[h1_match.end() :] if h1_match else raw_md

    # Untertitel-Zeile unter H1 in README.md entfernen (erscheint prominent auf dem Titelblatt)
    if spec.kind == "front":
        body_md = re.sub(
            r"^\*Leitfaden für Product Owner, Fachbereiche und Geschäftsführung\*\s*\n+",
            "",
            body_md,
        )

    body_html = md.render(body_md)

    # Interne Links und Querverweise umschreiben
    body_html = rewrite_links(body_html, filename_to_doc_id)

    # Abbildungsverzeichnis im Vorwort verlinken
    if spec.kind == "front":
        body_html = enhance_list_of_figures(body_html)

    # Deterministische Überschriften-Anker vergeben und H2 für Seitenleiste sammeln
    h2_entries: List[Tuple[str, str]] = []

    def add_heading_id(m: re.Match) -> str:
        tag = m.group(1)
        inner = m.group(2)
        base_slug = github_slug(inner)
        slug = base_slug or f"{spec.doc_id}-sec"
        if slug in used_ids:
            counter = 2
            while f"{slug}-{counter}" in used_ids:
                counter += 1
            slug = f"{slug}-{counter}"
        used_ids.add(slug)
        if tag == "h2":
            plain = html_lib.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
            h2_entries.append((slug, plain))
        return (
            f'<{tag} id="{slug}">{inner}'
            f'<a class="heading-anchor" href="#{slug}" aria-label="Link zum Abschnitt">#</a>'
            f"</{tag}>"
        )

    body_html = re.sub(
        r"<(h[234])>(.*?)</\1>", add_heading_id, body_html, flags=re.S
    )

    # 30-Sekunden-Zusammenfassungen als Callout hervorheben
    def style_blockquote(m: re.Match) -> str:
        inner = m.group(1)
        if "Das Wichtigste in 30 Sekunden" in inner:
            return f'<aside class="callout callout-overview">{inner}</aside>'
        return f'<blockquote class="callout callout-note">{inner}</blockquote>'

    body_html = re.sub(
        r"<blockquote>(.*?)</blockquote>", style_blockquote, body_html, flags=re.S
    )

    # Inline-SVG-Abbildungen einbetten (mit optionaler kursiver Bildunterschrift oder Alt-Text)
    fig_pattern = re.compile(
        r'<p><img\s+src="([^"]*fig-(\d{2})[^"]*\.svg)"\s+alt="([^"]*)"\s*/?></p>'
        r'(?:\s*<p><em>(.*?)</em></p>)?',
        flags=re.S,
    )

    def embed_figure(m: re.Match) -> str:
        src_rel = html_lib.unescape(m.group(1))
        fig_num = m.group(2)
        alt_text = html_lib.unescape(m.group(3)).strip()
        caption_html = m.group(4)
        svg_name = pathlib.Path(src_rel).name
        svg_path = ASSETS_DIR / svg_name
        if not svg_path.exists():
            raise FileNotFoundError(f"Fehlende SVG-Abbildung: {svg_path}")
        inline_svg = load_and_scope_svg(svg_path, fig_num, alt_text)
        fig_id = f"fig-{fig_num}"
        used_ids.add(fig_id)

        if caption_html:
            cap_formatted = re.sub(
                r"^(Abbildung\s+\d{1,2}:)",
                r"<strong>\1</strong>",
                caption_html.strip(),
            )
        else:
            escaped_alt = html_lib.escape(alt_text)
            if re.match(r"^Abbildung\s+\d{1,2}:", escaped_alt):
                cap_formatted = re.sub(
                    r"^(Abbildung\s+\d{1,2}:)",
                    r"<strong>\1</strong>",
                    escaped_alt,
                )
            else:
                cap_formatted = (
                    f"<strong>Abbildung {int(fig_num)}:</strong> {escaped_alt}"
                )

        embedded_figures.append(
            {
                "id": fig_id,
                "number": fig_num,
                "asset": svg_name,
                "chapter": spec.doc_id,
                "caption": html_lib.unescape(re.sub(r"<[^>]+>", "", cap_formatted)),
            }
        )
        return (
            f'<figure class="diagram-figure" id="{fig_id}">\n'
            f'  <div class="svg-frame">{inline_svg}</div>\n'
            f'  <figcaption>{cap_formatted}</figcaption>\n'
            f"</figure>"
        )

    body_html = fig_pattern.sub(embed_figure, body_html)

    # Tabellen responsiv umfassen und kompakte von langen Tabellen unterscheiden
    def add_path_wbr(cell_html: str) -> str:
        return re.sub(
            r"(<code\b[^>]*>)(.*?)(</code>)",
            lambda cm: cm.group(1) + cm.group(2).replace("/", "/<wbr>") + cm.group(3),
            cell_html,
            flags=re.S,
        )

    def wrap_table(m: re.Match) -> str:
        tbl = add_path_wbr(m.group(0))
        row_count = len(re.findall(r"<tr\b", tbl))
        col_count = 0
        first_tr = re.search(r"<tr\b[^>]*>(.*?)</tr>", tbl, flags=re.S)
        if first_tr:
            col_count = len(re.findall(r"<t[hd]\b", first_tr.group(1)))
        classes = ["table-wrap"]
        classes.append("table-compact" if row_count <= 9 else "table-long")
        if col_count >= 5:
            classes.append("table-wide")
        return f'<div class="{" ".join(classes)}">{tbl}</div>'

    body_html = re.sub(r"<table>.*?</table>", wrap_table, body_html, flags=re.S)

    # Code-Blöcke auszeichnen
    body_html = re.sub(
        r'<pre><code(?:\s+class="language-([^"]*)")?>',
        lambda m: (
            f'<pre class="code-block" data-lang="{m.group(1) or "text"}">'
            f'<code class="language-{m.group(1) or "text"}">'
        ),
        body_html,
    )

    # Kurze „Offene Ausbaustufen…“-Abschnitte zusammenhalten, damit Überschrift und Liste im Druck nicht reißen
    body_html = re.sub(
        r'(<h2\b[^>]*>Offene Ausbaustufen.*?</h2>\s*(?:<p>.*?</p>\s*)?<ul>.*?</ul>)',
        r'<div class="keep-section">\1</div>',
        body_html,
        flags=re.S,
    )

    return h1_title, body_html, h2_entries, word_count


def build_sidebar_html(
    specs: List[DocSpec],
    toc_map: Dict[str, List[Tuple[str, str]]],
) -> str:
    parts_order: List[str] = []
    grouped: Dict[str, List[DocSpec]] = {}
    for s in specs:
        if s.part_label not in grouped:
            parts_order.append(s.part_label)
            grouped[s.part_label] = []
        grouped[s.part_label].append(s)

    chunks: List[str] = []
    for part in parts_order:
        chunks.append('<div class="toc-group">')
        chunks.append(f'  <div class="toc-group-label">{html_lib.escape(part)}</div>')
        for spec in grouped[part]:
            h2s = toc_map.get(spec.doc_id, [])
            is_open = " open" if spec.doc_id in ("front-matter", "ch-01") else ""
            chunks.append(
                f'  <details class="toc-chapter"{is_open} data-doc="{spec.doc_id}">'
            )
            chunks.append(
                f'    <summary><a class="toc-ch-link" href="#{spec.doc_id}">'
                f"{html_lib.escape(spec.short_label)}</a></summary>"
            )
            if h2s:
                chunks.append('    <ul class="toc-sections">')
                for slug, title in h2s:
                    chunks.append(
                        f'      <li><a class="toc-sec-link" href="#{slug}">'
                        f"{html_lib.escape(title)}</a></li>"
                    )
                chunks.append("    </ul>")
            chunks.append("  </details>")
        chunks.append("</div>")
    return "\n".join(chunks)


def build_named_page_css(specs: List[DocSpec]) -> str:
    """Erzeugt kapitelbezogene @page-Regeln für lebende Kolumnentitel im A4-Druck."""
    rules: List[str] = []
    for spec in specs:
        page_name = f"sec-{spec.doc_id}"
        safe_title = spec.running_title.replace("\\", "\\\\").replace('"', '\\"')
        rules.append(
            f"""  @page {page_name} {{
    @top-left {{
      content: "NEXUS VERSTEHEN · PRAXISLEITFADEN";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7pt;
      font-weight: 600;
      letter-spacing: 0.07em;
      color: #64748b;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2.5pt;
      margin-bottom: 5pt;
    }}
    @top-right {{
      content: "{safe_title}";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7pt;
      font-weight: 500;
      color: #475569;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2.5pt;
      margin-bottom: 5pt;
    }}
    @bottom-left {{
      content: "Geprüfter Stand 2026-12-04  ·  Kontrolliertes Fachdeutsch";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7pt;
      color: #64748b;
      border-top: 0.5pt solid #cbd5e1;
      padding-top: 2.5pt;
      margin-top: 4pt;
    }}
    @bottom-right {{
      content: "Seite " counter(page) " von " counter(pages);
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7.2pt;
      font-weight: 600;
      color: #334155;
      border-top: 0.5pt solid #cbd5e1;
      padding-top: 2.5pt;
      margin-top: 4pt;
    }}
  }}
  article#{spec.doc_id} {{
    page: {page_name};
  }}"""
        )
    return "\n".join(rules)


def build_cover_html(total_words: int, figure_count: int) -> str:
    return f"""<header class="book-cover" id="cover">
  <div class="cover-top-section">
    <div class="cover-top-bar">
      <span class="cover-eyebrow">PRAXISLEITFADEN · PRODUCT OWNER, FACHBEREICHE &amp; GESCHÄFTSFÜHRUNG</span>
      <span class="cover-badge">GEPRÜFTER STAND 2026-12-04</span>
    </div>
    <div class="cover-accent-rule"></div>
    <h1 class="cover-title">Nexus verstehen</h1>
    <p class="cover-subtitle">
      Unternehmensprozesse algorithmisch denken, sicher ausführen und lückenlos beweisen
    </p>
    <p class="cover-lead">
      Ein klarer Leitfaden ohne Entwicklerjargon für Geschäftsführung, Product Owner, Fachbereiche,
      Revision, Compliance und Betriebsrat: Wie Nexus Geschäftsregeln vor dem Start mathematisch prüft,
      kritische Entscheidungen am Haltepunkt für Menschen stoppt und jeden Schritt unveränderlich belegt.
    </p>
  </div>

  <div class="cover-pillars">
    <div class="pillar-card">
      <div class="pillar-num">Teil I · Kapitel 01–03</div>
      <div class="pillar-name">Algorithmisch denken &amp; Lebenszyklus</div>
      <div class="pillar-desc">Vom losen Handbuch zum ausführbaren Geschäftsmodell. Zwei unabhängige Regelbeweiser prüfen den Fallraum vor dem Start. Fünf feste Stationen sichern Prüftor, Hardware-Zweitfaktor, Vier-Augen-Prinzip und zwei Zeitachsen.</div>
    </div>
    <div class="pillar-card">
      <div class="pillar-num">Teil II · Kapitel 04–05</div>
      <div class="pillar-name">Fähigkeiten, Normen &amp; Kosten</div>
      <div class="pillar-desc">Alle 22 gebundenen Fähigkeiten, Betriebsmodi A, B und C sowie Kostenbuch mit harten Monatsbudgets. 48 signierte Regelversionen über vier Vorrangschichten (Gesetz, Tarif, Betrieb, Vertrag).</div>
    </div>
    <div class="pillar-card">
      <div class="pillar-num">Teil II · Kapitel 06</div>
      <div class="pillar-name">Menschliche Hoheit &amp; KI-Grenzen</div>
      <div class="pillar-desc">Klare Trennung zwischen KI-Assistent (Dauerrollen-Grenze, Entwurf per Prüflink) und geschützter Werkbank (alleinige Hardware-Freigabe, 5-Reiter-Mitgliederverwaltung und Beweis-Vergleich).</div>
    </div>
    <div class="pillar-card">
      <div class="pillar-num">Teil III · Kapitel 07–08 &amp; Anhang</div>
      <div class="pillar-name">Datenschutz, Berechtigungskonzept &amp; Praxis</div>
      <div class="pillar-desc">Abgeschottete Arbeitsbereiche (Streams), 4-Klassen-Berechtigungskonzept mit Krypto-Löschung, unveränderliches Nachweisprotokoll, Führungs-Checklisten und 55 verbindliche Glossar-Definitionen.</div>
    </div>
  </div>

  <div class="cover-status-box">
    <div class="cover-status-hdr">Verbindliche Reifegrad-Einordnung vorab (Stand 2026-12-04)</div>
    <p class="cover-status-text">
      Nexus läuft heute noch nicht im Produktivbetrieb. Belegt sind Offline-Beweise (458 Pflicht-Theoreme),
      automatisierte Tests gegen echte Datenbanken und ein Cloud-Probelauf auf einem früheren Stand. Offene
      Ausbaustufen — darunter Live-Cloud-Prüfungen für den neuen Stand, der externe Zeuge im Prüfkonto und
      die durchgängige Oberflächen-Navigation — sind in diesem Leitfaden transparent ausgewiesen.
    </p>
  </div>

  <div class="cover-bottom-section">
    <div class="cover-meta-grid">
      <div class="meta-item">
        <span class="meta-label">Umfang</span>
        <span class="meta-value">8 Kapitel · Fach-Glossar</span>
      </div>
      <div class="meta-item">
        <span class="meta-label">Abbildungen</span>
        <span class="meta-value">{figure_count} Vektor-Grafiken (SVG)</span>
      </div>
      <div class="meta-item">
        <span class="meta-label">Textumfang</span>
        <span class="meta-value">{format_de_int(total_words)} Wörter</span>
      </div>
      <div class="meta-item">
        <span class="meta-label">Sprachstandard</span>
        <span class="meta-value">Kontrolliertes Fachdeutsch</span>
      </div>
    </div>

    <div class="cover-footer-note">
      Alle Kennzahlen, Ausbaustufen und Grenzen entsprechen dem geprüften Stand vom 2026-12-04 und stimmen
      mit dem englischsprachigen Architekturhandbuch (<code>architecture-book</code>) überein.
      Die Fachsprache folgt den Regeln des verbindlichen Glossars (Aktiv, Präsens, feste Begriffsbedeutung).
    </div>
  </div>
</header>"""


def build_chapter_html(
    spec: DocSpec,
    h1_title: str,
    body_html: str,
    prev_spec: Optional[DocSpec],
    next_spec: Optional[DocSpec],
    is_part_start: bool,
) -> str:
    kicker = spec.part_label
    badge = ""
    display_title = h1_title
    m = re.match(r"^(Kapitel\s+\d{2}|Anhang):\s*(.+)$", h1_title)
    if m:
        badge = m.group(1)
        display_title = m.group(2)
    elif spec.kind == "front":
        badge = "Einführung"
        display_title = "Vorwort, Lese-Pfade & Inhaltsverzeichnis"

    part_banner = ""
    if is_part_start and spec.kind in ("chapter", "appendix"):
        part_banner = f'<div class="part-ribbon">{html_lib.escape(kicker)}</div>'

    nav_links: List[str] = []
    if prev_spec:
        nav_links.append(
            f'<a class="chapter-nav-btn prev" href="#{prev_spec.doc_id}">'
            f'<span class="nav-dir">← Zurück</span>'
            f'<span class="nav-title">{html_lib.escape(prev_spec.short_label)}</span></a>'
        )
    else:
        nav_links.append("<span></span>")
    if next_spec:
        nav_links.append(
            f'<a class="chapter-nav-btn next" href="#{next_spec.doc_id}">'
            f'<span class="nav-dir">Weiter →</span>'
            f'<span class="nav-title">{html_lib.escape(next_spec.short_label)}</span></a>'
        )
    else:
        nav_links.append("<span></span>")

    part_inline_html = (
        f'<span class="chapter-part-inline">{html_lib.escape(kicker)}</span>'
        if badge.lower() != kicker.lower()
        else ""
    )

    # Führende 30-Sekunden-Box direkt unter den Kapitelkopf ziehen, damit beide im Druck zusammenbleiben
    overview_html = ""
    ov_match = re.match(
        r'^\s*(<aside class="callout callout-overview">.*?</aside>)\s*(?:<hr\s*/?>\s*)?',
        body_html,
        flags=re.S,
    )
    if ov_match:
        overview_html = ov_match.group(1)
        body_html = body_html[ov_match.end() :]

    return f"""<article class="book-chapter kind-{spec.kind}" id="{spec.doc_id}" data-running-title="{html_lib.escape(spec.running_title, quote=True)}">
  <header class="chapter-header">
    {part_banner}
    <div class="chapter-header-row">
      <span class="chapter-badge">{html_lib.escape(badge)}</span>
      {part_inline_html}
    </div>
    <h1 class="chapter-title">{html_lib.escape(display_title)}</h1>
  </header>
  {overview_html}
  <div class="chapter-body">
{body_html}
  </div>
  <nav class="chapter-pager" aria-label="Kapitelnavigation">
    {nav_links[0]}
    {nav_links[1]}
  </nav>
</article>"""


def build_css(named_page_css: str) -> str:
    return f"""
:root {{
  --bg: #ffffff;
  --bg-subtle: #f8fafc;
  --bg-elevated: #ffffff;
  --surface-tint: #f1f5f9;
  --sidebar-bg: #f8fafc;
  --text: #0f172a;
  --text-secondary: #334155;
  --text-muted: #64748b;
  --accent: #0f4c81;
  --accent-strong: #0a345a;
  --accent-soft: #e8f1fa;
  --accent-border: #bfdbfe;
  --amber-bg: #fffbeb;
  --amber-border: #fcd34d;
  --amber-accent: #b45309;
  --amber-text: #78350f;
  --border: #e2e8f0;
  --border-strong: #cbd5e1;
  --code-bg: #f1f5f9;
  --code-text: #0f172a;
  --table-head-bg: #0f2942;
  --table-head-text: #f8fafc;
  --table-stripe: #f8fafc;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 16px rgba(15, 23, 42, 0.08);
  --sidebar-w: 304px;
  --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", "Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif;
  --font-display: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", "Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif;
  --font-mono: ui-monospace, "SF Mono", "JetBrains Mono", "Cascadia Mono", Menlo, Monaco, Consolas, monospace;
}}

[data-theme="dark"] {{
  --bg: #0b1120;
  --bg-subtle: #111827;
  --bg-elevated: #151f32;
  --surface-tint: #1e293b;
  --sidebar-bg: #0f172a;
  --text: #e2e8f0;
  --text-secondary: #cbd5e1;
  --text-muted: #94a3b8;
  --accent: #60a5fa;
  --accent-strong: #93c5fd;
  --accent-soft: rgba(59, 130, 246, 0.14);
  --accent-border: rgba(96, 165, 250, 0.35);
  --amber-bg: rgba(217, 119, 6, 0.14);
  --amber-border: rgba(251, 191, 36, 0.42);
  --amber-accent: #fbbf24;
  --amber-text: #fde68a;
  --border: #1e293b;
  --border-strong: #334155;
  --code-bg: #1e293b;
  --code-text: #e2e8f0;
  --table-head-bg: #172554;
  --table-head-text: #f1f5f9;
  --table-stripe: rgba(30, 41, 59, 0.45);
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.35);
  --shadow-md: 0 6px 20px rgba(0, 0, 0, 0.45);
}}

*, *::before, *::after {{
  box-sizing: border-box;
}}

html {{
  scroll-behavior: smooth;
  font-size: 16px;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}}

body {{
  margin: 0;
  padding: 0;
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-sans);
  line-height: 1.64;
  transition: background-color 0.2s ease, color 0.2s ease;
}}

/* Lesefortschritt */
.reading-progress {{
  position: fixed;
  top: 0;
  left: 0;
  height: 3px;
  width: 0%;
  background: linear-gradient(90deg, #0f4c81, #2563eb, #0284c7);
  z-index: 1200;
  transition: width 0.08s linear;
}}

/* Seitenleiste Inhaltsverzeichnis */
.sidebar {{
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--sidebar-w);
  background: var(--sidebar-bg);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  z-index: 1000;
  transition: transform 0.24s ease;
}}

body.sidebar-collapsed .sidebar {{
  transform: translateX(calc(-1 * var(--sidebar-w)));
}}

.sidebar-header {{
  padding: 16px 16px 12px;
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}}

.sidebar-brand {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}}

.sidebar-title {{
  font-family: var(--font-display);
  font-size: 0.96rem;
  font-weight: 700;
  color: var(--text);
  text-decoration: none;
  letter-spacing: -0.01em;
}}

.sidebar-sub {{
  font-size: 0.72rem;
  color: var(--text-muted);
  margin-top: 2px;
}}

.sidebar-controls {{
  display: flex;
  gap: 6px;
  margin-bottom: 10px;
}}

.ctrl-btn {{
  flex: 1;
  appearance: none;
  border: 1px solid var(--border-strong);
  background: var(--bg-elevated);
  color: var(--text-secondary);
  font-family: var(--font-sans);
  font-size: 0.72rem;
  font-weight: 600;
  padding: 5px 6px;
  border-radius: 6px;
  cursor: pointer;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}}

.ctrl-btn:hover {{
  border-color: var(--accent);
  color: var(--accent);
}}

.toc-filter {{
  width: 100%;
  padding: 6px 10px;
  font-size: 0.8rem;
  font-family: var(--font-sans);
  color: var(--text);
  background: var(--bg);
  border: 1px solid var(--border-strong);
  border-radius: 6px;
  outline: none;
}}

.toc-filter:focus {{
  border-color: var(--accent);
  box-shadow: 0 0 0 2px var(--accent-soft);
}}

.sidebar-nav {{
  flex: 1;
  overflow-y: auto;
  padding: 12px 12px 28px;
}}

.toc-group {{
  margin-bottom: 14px;
}}

.toc-group-label {{
  font-size: 0.66rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-muted);
  padding: 4px 6px 4px;
}}

.toc-chapter {{
  margin-bottom: 2px;
}}

.toc-chapter summary {{
  list-style: none;
  display: flex;
  align-items: center;
  padding: 4px 6px;
  border-radius: 5px;
  cursor: pointer;
  user-select: none;
}}

.toc-chapter summary::-webkit-details-marker {{
  display: none;
}}

.toc-chapter summary::before {{
  content: "▸";
  font-size: 0.68rem;
  color: var(--text-muted);
  width: 14px;
  flex-shrink: 0;
  transition: transform 0.15s ease;
}}

.toc-chapter[open] > summary::before {{
  transform: rotate(90deg);
}}

.toc-ch-link {{
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--text-secondary);
  text-decoration: none;
  line-height: 1.35;
  flex: 1;
}}

.toc-ch-link:hover, .toc-ch-link.active {{
  color: var(--accent);
}}

.toc-sections {{
  list-style: none;
  margin: 2px 0 6px 14px;
  padding: 0 0 0 8px;
  border-left: 1px solid var(--border);
}}

.toc-sec-link {{
  display: block;
  padding: 2.5px 6px;
  font-size: 0.74rem;
  color: var(--text-muted);
  text-decoration: none;
  line-height: 1.35;
  border-radius: 4px;
}}

.toc-sec-link:hover {{
  color: var(--text);
  background: var(--surface-tint);
}}

.toc-sec-link.active {{
  color: var(--accent);
  background: var(--accent-soft);
  font-weight: 600;
}}

.sidebar-reopen {{
  position: fixed;
  top: 14px;
  left: 14px;
  z-index: 1050;
  appearance: none;
  border: 1px solid var(--border-strong);
  background: var(--bg-elevated);
  color: var(--text);
  font-family: var(--font-sans);
  font-size: 0.8rem;
  font-weight: 600;
  padding: 7px 11px;
  border-radius: 8px;
  box-shadow: var(--shadow-md);
  cursor: pointer;
  display: none;
  align-items: center;
  gap: 6px;
}}

body.sidebar-collapsed .sidebar-reopen {{
  display: inline-flex;
}}

/* Hauptbereich */
.book-main {{
  margin-left: var(--sidebar-w);
  padding: 36px 44px 80px;
  transition: margin-left 0.24s ease;
}}

body.sidebar-collapsed .book-main {{
  margin-left: 0;
}}

.book-container {{
  max-width: 880px;
  margin: 0 auto;
}}

/* Titelseite */
.book-cover {{
  background: linear-gradient(155deg, var(--bg-subtle) 0%, var(--bg) 62%, var(--accent-soft) 100%);
  border: 1px solid var(--border);
  border-top: 5px solid var(--accent);
  border-radius: 14px;
  padding: 40px 44px 36px;
  margin-bottom: 44px;
  box-shadow: var(--shadow-sm);
}}

.cover-top-bar {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 18px;
}}

.cover-eyebrow {{
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.09em;
  color: var(--accent);
}}

.cover-badge {{
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  color: var(--accent-strong);
  background: var(--accent-soft);
  border: 1px solid var(--accent-border);
  padding: 3px 10px;
  border-radius: 999px;
}}

.cover-accent-rule {{
  width: 68px;
  height: 4px;
  border-radius: 2px;
  background: var(--accent);
  margin-bottom: 18px;
}}

.cover-title {{
  font-family: var(--font-display);
  font-size: 2.65rem;
  font-weight: 800;
  line-height: 1.1;
  letter-spacing: -0.025em;
  margin: 0 0 12px;
  color: var(--text);
}}

.cover-subtitle {{
  font-size: 1.18rem;
  font-weight: 600;
  line-height: 1.42;
  color: var(--accent-strong);
  margin: 0 0 12px;
  max-width: 740px;
}}

.cover-lead {{
  font-size: 0.95rem;
  line-height: 1.56;
  color: var(--text-secondary);
  margin: 0 0 24px;
  max-width: 760px;
}}

.cover-pillars {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}}

.pillar-card {{
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  border-left: 3px solid var(--accent);
  border-radius: 8px;
  padding: 12px 14px;
}}

.pillar-num {{
  font-size: 0.68rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: var(--accent);
}}

.pillar-name {{
  font-family: var(--font-display);
  font-size: 0.96rem;
  font-weight: 700;
  color: var(--text);
  margin: 2px 0 4px;
}}

.pillar-desc {{
  font-size: 0.81rem;
  line-height: 1.46;
  color: var(--text-secondary);
}}

.cover-status-box {{
  background: var(--amber-bg);
  border: 1px solid var(--amber-border);
  border-left: 4px solid var(--amber-accent);
  border-radius: 8px;
  padding: 12px 16px;
  margin-bottom: 20px;
}}

.cover-status-hdr {{
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--amber-accent);
  margin-bottom: 5px;
}}

.cover-status-text {{
  font-size: 0.83rem;
  line-height: 1.48;
  color: var(--amber-text);
  margin: 0;
}}

.cover-status-text code {{
  font-family: var(--font-mono);
  font-size: 0.88em;
  padding: 0.08em 0.3em;
  border-radius: 3px;
  background: rgba(180, 83, 9, 0.1);
}}

.cover-meta-grid {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 18px;
}}

.meta-item {{
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--bg-elevated);
  display: flex;
  flex-direction: column;
  gap: 2px;
}}

.meta-label {{
  font-size: 0.68rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-muted);
}}

.meta-value {{
  font-size: 0.86rem;
  font-weight: 700;
  color: var(--text);
}}

.cover-footer-note {{
  font-size: 0.78rem;
  line-height: 1.48;
  color: var(--text-muted);
  border-top: 1px solid var(--border);
  padding-top: 12px;
}}

.cover-footer-note code {{
  font-family: var(--font-mono);
  font-size: 0.9em;
}}

/* Kapitel */
.book-chapter {{
  padding-top: 28px;
  margin-bottom: 52px;
  border-top: 2px solid var(--border-strong);
}}

.book-chapter.kind-front {{
  border-top: none;
  padding-top: 0;
}}

.part-ribbon {{
  display: inline-block;
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #ffffff;
  background: var(--accent);
  padding: 4px 10px;
  border-radius: 4px;
  margin-bottom: 12px;
}}

.chapter-header {{
  margin-bottom: 20px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border);
}}

.chapter-header-row {{
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}}

.chapter-badge {{
  font-size: 0.76rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--accent);
}}

.chapter-part-inline {{
  font-size: 0.76rem;
  color: var(--text-muted);
}}

.chapter-title {{
  font-family: var(--font-display);
  font-size: 1.88rem;
  font-weight: 800;
  line-height: 1.18;
  letter-spacing: -0.02em;
  margin: 0;
  color: var(--text);
}}

/* Typografie im Kapiteltext */
.chapter-body h2 {{
  font-family: var(--font-display);
  font-size: 1.32rem;
  font-weight: 700;
  line-height: 1.28;
  letter-spacing: -0.015em;
  color: var(--text);
  margin: 1.85em 0 0.65em;
  padding-bottom: 5px;
  border-bottom: 1px solid var(--border);
}}

.chapter-body h3 {{
  font-family: var(--font-display);
  font-size: 1.07rem;
  font-weight: 700;
  line-height: 1.32;
  color: var(--text);
  margin: 1.4em 0 0.45em;
}}

.chapter-body h4 {{
  font-size: 0.96rem;
  font-weight: 700;
  color: var(--text-secondary);
  margin: 1.15em 0 0.35em;
}}

.heading-anchor {{
  margin-left: 7px;
  color: var(--text-muted);
  text-decoration: none;
  font-weight: 400;
  opacity: 0;
  transition: opacity 0.15s ease;
}}

h2:hover .heading-anchor,
h3:hover .heading-anchor,
h4:hover .heading-anchor {{
  opacity: 0.75;
}}

.chapter-body p {{
  margin: 0 0 0.9em;
  color: var(--text);
}}

.chapter-body ul,
.chapter-body ol {{
  margin: 0 0 1em;
  padding-left: 1.45em;
}}

.chapter-body li {{
  margin-bottom: 0.35em;
}}

.chapter-body li > p {{
  margin-bottom: 0.35em;
}}

.chapter-body hr {{
  border: 0;
  border-top: 1px solid var(--border);
  margin: 1.6em 0;
}}

.chapter-body a {{
  color: var(--accent);
  text-decoration: underline;
  text-decoration-thickness: 1px;
  text-underline-offset: 2px;
}}

.chapter-body a:hover {{
  color: var(--accent-strong);
}}

.cross-book-ref {{
  color: var(--text-secondary);
  border-bottom: 1px dotted var(--border-strong);
  cursor: help;
}}

.book-chapter code {{
  font-family: var(--font-mono);
  font-size: 0.85em;
  background: var(--code-bg);
  color: var(--code-text);
  padding: 0.12em 0.36em;
  border-radius: 4px;
  border: 1px solid var(--border);
  overflow-wrap: break-word;
  word-break: normal;
}}

.chapter-body pre.code-block {{
  background: var(--bg-subtle);
  border: 1px solid var(--border-strong);
  border-left: 3px solid var(--accent);
  border-radius: 7px;
  padding: 12px 15px;
  overflow-x: auto;
  margin: 1em 0 1.2em;
  line-height: 1.5;
}}

.chapter-body pre.code-block code {{
  background: transparent;
  border: none;
  padding: 0;
  font-size: 0.82rem;
  word-break: normal;
  white-space: pre-wrap;
}}

/* Hervorhebungen (30-Sekunden-Überblick) */
.callout {{
  margin: 0 0 1.4em;
  padding: 14px 18px;
  border-radius: 8px;
  border: 1px solid var(--accent-border);
  border-left: 4px solid var(--accent);
  background: var(--accent-soft);
}}

.callout p {{
  margin: 0 0 0.45em;
  font-size: 0.94rem;
  line-height: 1.55;
  color: var(--text);
}}

.callout p:last-child {{
  margin-bottom: 0;
}}

.callout-overview strong:first-child {{
  color: var(--accent-strong);
}}

/* Tabellen */
.table-wrap {{
  width: 100%;
  overflow-x: auto;
  margin: 1.1em 0 1.45em;
  border: 1px solid var(--border-strong);
  border-radius: 8px;
  background: var(--bg-elevated);
}}

.table-wrap table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.86rem;
  line-height: 1.46;
}}

.table-wrap thead th {{
  background: var(--table-head-bg);
  color: var(--table-head-text);
  font-weight: 600;
  text-align: left;
  padding: 8px 10px;
  border-bottom: 1px solid var(--border-strong);
  vertical-align: bottom;
}}

.table-wrap thead th code {{
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
  border-color: rgba(255, 255, 255, 0.28);
}}

.table-wrap tbody td {{
  padding: 7px 10px;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
  overflow-wrap: break-word;
  word-break: normal;
}}

.table-wrap tbody td:first-child {{
  min-width: 112px;
}}

.table-wrap tbody tr:last-child td {{
  border-bottom: none;
}}

.table-wrap tbody tr:nth-child(even) {{
  background: var(--table-stripe);
}}

.table-wrap code {{
  font-size: 0.83em;
  padding: 0.08em 0.28em;
}}

/* Abbildungen */
.diagram-figure {{
  margin: 1.5em 0 1.75em;
  padding: 0;
}}

.svg-frame {{
  background: #ffffff;
  border: 1px solid var(--border-strong);
  border-radius: 10px;
  padding: 12px;
  box-shadow: var(--shadow-sm);
}}

[data-theme="dark"] .svg-frame {{
  border-color: #475569;
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.5);
}}

.embedded-diagram {{
  width: 100%;
  height: auto;
  display: block;
}}

.diagram-figure figcaption {{
  margin-top: 8px;
  font-size: 0.84rem;
  line-height: 1.45;
  color: var(--text-muted);
  text-align: center;
  padding: 0 8px;
}}

.diagram-figure figcaption strong {{
  color: var(--text-secondary);
}}

/* Kapitel-Blättern */
.chapter-pager {{
  display: flex;
  justify-content: space-between;
  gap: 14px;
  margin-top: 32px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}}

.chapter-nav-btn {{
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 10px 14px;
  border: 1px solid var(--border);
  border-radius: 8px;
  text-decoration: none;
  background: var(--bg-subtle);
  max-width: 48%;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}}

.chapter-nav-btn:hover {{
  border-color: var(--accent);
  background: var(--accent-soft);
}}

.chapter-nav-btn.next {{
  text-align: right;
  margin-left: auto;
}}

.nav-dir {{
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-muted);
}}

.nav-title {{
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--accent);
}}

/* Nach oben */
.back-to-top {{
  position: fixed;
  right: 22px;
  bottom: 22px;
  z-index: 950;
  appearance: none;
  border: 1px solid var(--border-strong);
  background: var(--bg-elevated);
  color: var(--text-secondary);
  font-size: 0.78rem;
  font-weight: 600;
  padding: 8px 12px;
  border-radius: 999px;
  box-shadow: var(--shadow-md);
  cursor: pointer;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.2s ease, border-color 0.15s ease;
}}

.back-to-top.visible {{
  opacity: 1;
  pointer-events: auto;
}}

.back-to-top:hover {{
  border-color: var(--accent);
  color: var(--accent);
}}

/* Responsiv (nur Bildschirm — niemals bei A4-Druckbreite auslösen) */
@media screen and (max-width: 1024px) {{
  .sidebar {{
    transform: translateX(calc(-1 * var(--sidebar-w)));
  }}
  body.mobile-nav-open .sidebar {{
    transform: translateX(0);
    box-shadow: 0 0 40px rgba(0, 0, 0, 0.35);
  }}
  .sidebar-reopen {{
    display: inline-flex;
  }}
  .book-main {{
    margin-left: 0;
    padding: 58px 20px 64px;
  }}
  .cover-pillars,
  .cover-meta-grid {{
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }}
}}

/* =====================================================================
   DRUCK- UND PDF-LAYOUT (A4, Leitfaden für PO & Geschäftsführung)
   ===================================================================== */
@media print {{
  @page {{
    size: A4 portrait;
    margin: 11.5mm 11.5mm 12mm 11.5mm;
    @top-left {{
      content: "NEXUS VERSTEHEN · PRAXISLEITFADEN";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7pt;
      font-weight: 600;
      letter-spacing: 0.07em;
      color: #64748b;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2.5pt;
      margin-bottom: 5pt;
    }}
    @top-right {{
      content: "Geprüfter Stand 2026-12-04";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7pt;
      color: #475569;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2.5pt;
      margin-bottom: 5pt;
    }}
    @bottom-left {{
      content: "Geprüfter Stand 2026-12-04  ·  Kontrolliertes Fachdeutsch";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7pt;
      color: #64748b;
      border-top: 0.5pt solid #cbd5e1;
      padding-top: 2.5pt;
      margin-top: 4pt;
    }}
    @bottom-right {{
      content: "Seite " counter(page) " von " counter(pages);
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7.2pt;
      font-weight: 600;
      color: #334155;
      border-top: 0.5pt solid #cbd5e1;
      padding-top: 2.5pt;
      margin-top: 4pt;
    }}
  }}

  @page :first {{
    margin: 14mm 13mm 14mm 13mm;
    @top-left {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
    @bottom-left {{ content: none; border: none; }}
    @bottom-right {{ content: none; border: none; }}
  }}

{named_page_css}

  :root, [data-theme="dark"] {{
    --bg: #ffffff;
    --bg-subtle: #f8fafc;
    --bg-elevated: #ffffff;
    --surface-tint: #f1f5f9;
    --text: #0f172a;
    --text-secondary: #334155;
    --text-muted: #475569;
    --accent: #0f4c81;
    --accent-strong: #0a345a;
    --accent-soft: #eef5fc;
    --accent-border: #bfdbfe;
    --amber-bg: #fffbeb;
    --amber-border: #f59e0b;
    --amber-accent: #b45309;
    --amber-text: #78350f;
    --border: #d8e1ec;
    --border-strong: #94a3b8;
    --code-bg: #eef2f6;
    --code-text: #0f172a;
    --table-head-bg: #0f2942;
    --table-head-text: #ffffff;
    --table-stripe: #f8fafc;
    --font-sans: "Helvetica Neue", Helvetica, Arial, sans-serif;
    --font-display: "Helvetica Neue", Helvetica, Arial, sans-serif;
    --font-mono: Menlo, Monaco, Consolas, monospace;
  }}

  * {{
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}

  .sidebar,
  .sidebar-reopen,
  .reading-progress,
  .chapter-pager,
  .back-to-top,
  .heading-anchor {{
    display: none !important;
  }}

  html {{
    font-size: 7.65pt;
  }}

  body {{
    background: #ffffff !important;
    color: #0f172a !important;
    font-family: var(--font-sans);
    line-height: 1.28;
    hyphens: auto;
  }}

  .book-main {{
    margin: 0 !important;
    padding: 0 !important;
  }}

  .book-container {{
    max-width: none !important;
    width: 100% !important;
  }}

  /* Vollseitiges Titelblatt auf Seite 1 */
  .book-cover {{
    min-height: 263mm;
    background: #f8fafc !important;
    border: 1pt solid #cbd5e1;
    border-top: 5pt solid #0f4c81;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 16mm 13mm 13mm;
    margin: 0;
    border-radius: 4pt;
    box-shadow: none;
    hyphens: none;
    break-after: page;
    page-break-after: always;
  }}

  .cover-top-bar {{
    flex-wrap: nowrap;
    gap: 8pt;
  }}

  .cover-eyebrow {{
    font-size: 6.9pt;
    letter-spacing: 0.06em;
  }}

  .cover-badge {{
    font-size: 6.9pt;
    padding: 2pt 7.5pt;
    white-space: nowrap;
  }}

  .cover-title {{
    font-size: 29pt;
    margin: 8pt 0 8pt;
  }}

  .cover-subtitle {{
    font-size: 11.8pt;
    margin-bottom: 10pt;
  }}

  .cover-lead {{
    font-size: 8.8pt;
    line-height: 1.45;
    margin-bottom: 14pt;
  }}

  .cover-pillars {{
    gap: 8pt;
    margin-bottom: 12pt;
  }}

  .pillar-card {{
    padding: 8.5pt 10pt;
  }}

  .pillar-num {{
    font-size: 7pt;
  }}

  .pillar-name {{
    font-size: 9.2pt;
  }}

  .pillar-desc {{
    font-size: 7.9pt;
    line-height: 1.36;
  }}

  .cover-status-box {{
    padding: 9pt 11pt;
    margin-bottom: 12pt;
  }}

  .cover-status-hdr {{
    font-size: 7.2pt;
  }}

  .cover-status-text {{
    font-size: 8pt;
    line-height: 1.38;
  }}

  .cover-meta-grid {{
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 8pt;
    margin-bottom: 10pt;
  }}

  .meta-item {{
    padding: 7pt 9pt;
  }}

  .meta-label {{
    font-size: 6.8pt;
  }}

  .meta-value {{
    font-size: 8.4pt;
  }}

  .cover-footer-note {{
    font-size: 7.5pt;
    padding-top: 8pt;
  }}

  /* Kapitel-Seitenumbruch und Typografie (einspaltig für klare Lesbarkeit) */
  .book-chapter {{
    border-top: none;
    padding-top: 0;
    margin-bottom: 0;
    break-before: page;
    page-break-before: always;
  }}

  .part-ribbon {{
    font-size: 6.8pt;
    padding: 2.2pt 7pt;
    margin-bottom: 4.5pt;
  }}

  .chapter-header {{
    margin-bottom: 7.5pt;
    padding-bottom: 5pt;
    border-bottom: 1.2pt solid #0f4c81;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .chapter-header-row {{
    margin-bottom: 1.5pt;
  }}

  .chapter-badge, .chapter-part-inline {{
    font-size: 7.4pt;
  }}

  .chapter-title {{
    font-size: 14.5pt;
    line-height: 1.16;
    hyphens: none;
  }}

  .chapter-body hr {{
    display: none;
  }}

  .chapter-body h2 {{
    font-size: 9.5pt;
    margin: 6.5pt 0 2.2pt;
    padding-bottom: 1.5pt;
    hyphens: none;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .chapter-body h3 {{
    font-size: 8.35pt;
    margin: 5pt 0 1.5pt;
    hyphens: none;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .chapter-body h4 {{
    font-size: 7.8pt;
    margin: 4pt 0 1.2pt;
    hyphens: none;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .chapter-body p {{
    margin: 0 0 3.1pt;
    orphans: 3;
    widows: 3;
  }}

  .chapter-body p:has(+ ul),
  .chapter-body p:has(+ ol) {{
    break-after: avoid;
    page-break-after: avoid;
  }}

  .chapter-body ul,
  .chapter-body ol {{
    margin: 0 0 3.4pt;
    padding-left: 12.5pt;
  }}

  .chapter-body li {{
    margin-bottom: 1.0pt;
  }}

  .chapter-body a {{
    color: #0f4c81;
    text-decoration: none;
  }}

  .cross-book-ref {{
    border-bottom: none;
    color: #334155;
  }}

  .book-chapter code {{
    font-size: 7.4pt;
    background: #eef2f6;
    border: none;
    padding: 0.3pt 2.2pt;
    border-radius: 2pt;
  }}

  .chapter-body pre.code-block {{
    padding: 5pt 8pt;
    margin: 5pt 0 6pt;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .chapter-body pre.code-block code {{
    font-size: 7.2pt;
    background: transparent;
  }}

  .callout {{
    padding: 5pt 8pt;
    margin: 0 0 5.5pt;
    border-radius: 4pt;
    break-inside: avoid;
    page-break-inside: avoid;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .callout p {{
    font-size: 7.75pt;
    line-height: 1.29;
  }}

  /* Kompaktes Vorwort + Inhalts- & Abbildungsverzeichnis */
  .book-chapter.kind-front .chapter-body {{
    font-size: 7.5pt;
    line-height: 1.26;
  }}

  .book-chapter.kind-front .chapter-body h2 {{
    font-size: 9.2pt;
    margin: 6pt 0 2pt;
  }}

  .book-chapter.kind-front .chapter-body h3 {{
    font-size: 8.1pt;
    margin: 4.5pt 0 1.5pt;
  }}

  .book-chapter.kind-front .table-wrap table:has(th:nth-child(4)) td:nth-child(1),
  .book-chapter.kind-front .table-wrap table:has(th:nth-child(4)) td:nth-child(3) {{
    white-space: nowrap;
    min-width: 0;
  }}

  /* Kompakte Abschluss-Abschnitte (z. B. Offene Ausbaustufen) zusammenhalten */
  .keep-section {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  /* Drucktabellen */
  .table-wrap {{
    overflow: visible !important;
    margin: 4pt 0 5.5pt;
    border: none;
    border-radius: 0;
    background: transparent;
  }}

  .table-wrap.table-compact {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .table-wrap.table-long {{
    break-inside: auto;
    page-break-inside: auto;
  }}

  .table-wrap table {{
    font-size: 6.85pt;
    line-height: 1.21;
    border: 0.5pt solid #94a3b8;
  }}

  .table-wrap.table-wide table {{
    font-size: 6.6pt;
    line-height: 1.19;
  }}

  .book-chapter.kind-appendix .table-wrap table {{
    font-size: 6.35pt;
    line-height: 1.14;
  }}

  .book-chapter.kind-appendix .table-wrap tbody td {{
    padding: 1.65pt 3.8pt;
  }}

  .table-wrap thead {{
    display: table-header-group;
  }}

  .table-wrap tr {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .table-wrap thead th {{
    padding: 2.6pt 4pt;
    border: 0.5pt solid #1e3a5f;
    hyphens: none;
  }}

  .table-wrap thead th code {{
    font-size: 6.4pt;
    background: rgba(255, 255, 255, 0.16);
    color: #ffffff;
    border: none;
  }}

  .table-wrap tbody td {{
    padding: 2.1pt 4pt;
    border: 0.45pt solid #cbd5e1;
    overflow-wrap: break-word;
    word-break: normal;
    hyphens: auto;
  }}

  .table-wrap tbody td:first-child {{
    min-width: 96pt;
    hyphens: none;
  }}

  .table-wrap code {{
    font-size: 6.5pt;
    padding: 0.15pt 1.5pt;
    background: #eef2f6;
    border: none;
    word-break: normal;
    overflow-wrap: break-word;
  }}

  /* Druck-Abbildungen: gestochen scharfe Vektoren, untrennbar von Bildunterschrift */
  .diagram-figure {{
    margin: 5pt 0 6.5pt;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .svg-frame {{
    padding: 4pt;
    border-radius: 4pt;
    border: 0.6pt solid #cbd5e1;
    box-shadow: none;
  }}

  .embedded-diagram {{
    width: 100%;
    max-height: 88mm;
    height: auto;
    margin: 0 auto;
  }}

  .diagram-figure figcaption {{
    margin-top: 3pt;
    font-size: 7.4pt;
    line-height: 1.28;
  }}
}}
"""


def build_js() -> str:
    return """
(function() {
  const root = document.documentElement;
  const body = document.body;
  const themeBtn = document.getElementById('theme-toggle');
  const collapseBtn = document.getElementById('sidebar-collapse');
  const reopenBtn = document.getElementById('sidebar-reopen');
  const printBtn = document.getElementById('print-book');
  const filterInput = document.getElementById('toc-filter');
  const progressBar = document.getElementById('reading-progress');
  const backToTop = document.getElementById('back-to-top');

  function safeGet(k) {
    try { return localStorage.getItem(k); } catch (_) { return null; }
  }
  function safeSet(k, v) {
    try { localStorage.setItem(k, v); } catch (_) {}
  }

  // Standard: Hellmodus, optional umschaltbar auf Dunkelmodus
  function applyTheme(mode) {
    if (mode === 'dark') {
      root.setAttribute('data-theme', 'dark');
      if (themeBtn) themeBtn.textContent = '☀ Hell';
    } else {
      root.removeAttribute('data-theme');
      if (themeBtn) themeBtn.textContent = '☾ Dunkel';
    }
  }
  applyTheme(safeGet('nexus-executive-guide-de-theme') || 'light');

  if (themeBtn) {
    themeBtn.addEventListener('click', function() {
      const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      safeSet('nexus-executive-guide-de-theme', next);
    });
  }

  // Seitenleiste ein- und ausblenden (Desktop & Mobil)
  function isMobile() { return window.innerWidth <= 1024; }

  if (collapseBtn) {
    collapseBtn.addEventListener('click', function() {
      if (isMobile()) {
        body.classList.remove('mobile-nav-open');
      } else {
        body.classList.add('sidebar-collapsed');
      }
    });
  }
  if (reopenBtn) {
    reopenBtn.addEventListener('click', function() {
      if (isMobile()) {
        body.classList.toggle('mobile-nav-open');
      } else {
        body.classList.remove('sidebar-collapsed');
      }
    });
  }

  if (printBtn) {
    printBtn.addEventListener('click', function() { window.print(); });
  }

  // Live-Suche im Inhaltsverzeichnis
  if (filterInput) {
    filterInput.addEventListener('input', function() {
      const q = this.value.trim().toLowerCase();
      document.querySelectorAll('.toc-chapter').forEach(function(det) {
        const chText = (det.querySelector('.toc-ch-link')?.textContent || '').toLowerCase();
        let anySec = false;
        det.querySelectorAll('.toc-sections li').forEach(function(li) {
          const t = (li.textContent || '').toLowerCase();
          const match = !q || t.includes(q) || chText.includes(q);
          li.style.display = match ? '' : 'none';
          if (match) anySec = true;
        });
        const show = !q || chText.includes(q) || anySec;
        det.style.display = show ? '' : 'none';
        if (q && show) det.open = true;
      });
    });
  }

  // Mobile Seitenleiste nach Auswahl schließen
  document.querySelectorAll('.sidebar-nav a').forEach(function(a) {
    a.addEventListener('click', function() {
      if (isMobile()) body.classList.remove('mobile-nav-open');
    });
  });

  // Lesefortschritt & Nach-oben-Schaltfläche
  function onScroll() {
    const docH = document.documentElement.scrollHeight - window.innerHeight;
    const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
    if (progressBar) progressBar.style.width = pct.toFixed(1) + '%';
    if (backToTop) {
      if (window.scrollY > 500) backToTop.classList.add('visible');
      else backToTop.classList.remove('visible');
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  if (backToTop) {
    backToTop.addEventListener('click', function() {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  // Aktiven Abschnitt im Inhaltsverzeichnis markieren
  const secLinks = new Map();
  document.querySelectorAll('.toc-sec-link').forEach(function(a) {
    const id = a.getAttribute('href')?.slice(1);
    if (id) secLinks.set(id, a);
  });
  const chLinks = new Map();
  document.querySelectorAll('.toc-ch-link').forEach(function(a) {
    const id = a.getAttribute('href')?.slice(1);
    if (id) chLinks.set(id, a);
  });

  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(function(entries) {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        const id = entry.target.id;
        if (secLinks.has(id)) {
          secLinks.forEach(el => el.classList.remove('active'));
          const link = secLinks.get(id);
          link.classList.add('active');
          const parentDet = link.closest('details.toc-chapter');
          if (parentDet) parentDet.open = true;
        }
        const art = entry.target.closest('article.book-chapter');
        if (art && chLinks.has(art.id)) {
          chLinks.forEach(el => el.classList.remove('active'));
          chLinks.get(art.id).classList.add('active');
        }
      }
    }, { rootMargin: '-12% 0px -75% 0px', threshold: 0 });

    document.querySelectorAll('article.book-chapter, .chapter-body h2[id]').forEach(function(el) {
      observer.observe(el);
    });
  }
})();
"""


def validate_compiled_html(full_html: str, expected_svg_count: int) -> None:
    """Prüft interne Anker, eindeutige IDs, eingebettete SVGs und Eigenständigkeit."""
    raw_ids = re.findall(r'\bid="([^"]+)"', full_html)
    dup_ids = [k for k, v in Counter(raw_ids).items() if v > 1]
    if dup_ids:
        raise RuntimeError(f"Doppelte HTML-/SVG-IDs gefunden: {sorted(dup_ids)}")

    all_ids = set(raw_ids)
    broken = []
    for m in re.finditer(r'href="#([^"]+)"', full_html):
        target = m.group(1)
        if target not in all_ids:
            broken.append(target)
    if broken:
        raise RuntimeError(f"Defekte interne Anker: {sorted(set(broken))}")

    leftover_rel = re.findall(r'href="([^"]+\.(?:md|svg)(?:#[^"]*)?)"', full_html)
    if leftover_rel:
        raise RuntimeError(f"Nicht umgeschriebene relative Links: {leftover_rel}")

    embedded_svgs = re.findall(r'<svg id="svg-fig-\d{2}"', full_html)
    if len(embedded_svgs) != expected_svg_count:
        raise RuntimeError(
            f"Erwartet: {expected_svg_count} eingebettete SVGs, gefunden: {len(embedded_svgs)}"
        )

    if re.search(r"<img\b", full_html):
        raise RuntimeError("Nicht eingebettetes <img>-Element in der HTML-Ausgabe gefunden")
    if re.search(r'(?:src|href)="https?://', full_html):
        raise RuntimeError("Externe HTTP-Ressource in der eigenständigen HTML-Ausgabe gefunden")


def build_html() -> Dict[str, object]:
    specs = get_book_specs()
    filename_to_doc_id = {s.filename: s.doc_id for s in specs}
    md = create_markdown_parser()

    used_ids: set = {"cover"}
    for s in specs:
        used_ids.add(s.doc_id)

    embedded_figures: List[Dict[str, str]] = []
    toc_map: Dict[str, List[Tuple[str, str]]] = {}
    rendered_docs: List[Tuple[DocSpec, str, str, int]] = []
    word_counts: List[Dict[str, object]] = []
    total_words = 0

    for spec in specs:
        h1_title, body_html, h2_entries, words = render_document(
            spec, md, filename_to_doc_id, used_ids, embedded_figures
        )
        toc_map[spec.doc_id] = h2_entries
        rendered_docs.append((spec, h1_title, body_html, words))
        word_counts.append(
            {
                "id": spec.doc_id,
                "file": str(spec.path.relative_to(BOOK_DIR)),
                "title": h1_title,
                "words": words,
            }
        )
        total_words += words

    articles_html: List[str] = []
    seen_parts: set = set()
    for idx, (spec, h1_title, body_html, _words) in enumerate(rendered_docs):
        prev_spec = specs[idx - 1] if idx > 0 else None
        next_spec = specs[idx + 1] if idx + 1 < len(specs) else None
        is_part_start = spec.part_label not in seen_parts
        seen_parts.add(spec.part_label)
        articles_html.append(
            build_chapter_html(
                spec, h1_title, body_html, prev_spec, next_spec, is_part_start
            )
        )

    cover_html = build_cover_html(total_words, len(embedded_figures))
    sidebar_html = build_sidebar_html(specs, toc_map)
    named_page_css = build_named_page_css(specs)
    css_text = build_css(named_page_css)
    js_text = build_js()

    full_html = f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Nexus verstehen — Leitfaden für Product Owner, Fachbereiche und Geschäftsführung</title>
  <meta name="description" content="Praxisleitfaden für Product Owner, Fachbereiche und Geschäftsführung: Unternehmensprozesse algorithmisch denken, deterministisch ausführen und lückenlos beweisen.">
  <style>
{css_text}
  </style>
</head>
<body>
  <div class="reading-progress" id="reading-progress" aria-hidden="true"></div>

  <button class="sidebar-reopen" id="sidebar-reopen" type="button" aria-label="Inhaltsverzeichnis öffnen">
    ☰ Inhalt
  </button>

  <aside class="sidebar" aria-label="Inhaltsverzeichnis">
    <div class="sidebar-header">
      <div class="sidebar-brand">
        <div>
          <a class="sidebar-title" href="#cover">Nexus verstehen</a>
          <div class="sidebar-sub">Stand 2026-12-04 · 8 Kapitel · {len(embedded_figures)} Abbildungen</div>
        </div>
      </div>
      <div class="sidebar-controls">
        <button class="ctrl-btn" id="theme-toggle" type="button" title="Hell-/Dunkelmodus umschalten">☾ Dunkel</button>
        <button class="ctrl-btn" id="print-book" type="button" title="Drucken oder als PDF speichern">⎙ Drucken</button>
        <button class="ctrl-btn" id="sidebar-collapse" type="button" title="Inhaltsverzeichnis ausblenden">✕ Leiste</button>
      </div>
      <input class="toc-filter" id="toc-filter" type="search" placeholder="Kapitel &amp; Abschnitte suchen…" aria-label="Inhaltsverzeichnis durchsuchen">
    </div>
    <nav class="sidebar-nav">
{sidebar_html}
    </nav>
  </aside>

  <main class="book-main">
    <div class="book-container">
{cover_html}
{"".join(articles_html)}
    </div>
  </main>

  <button class="back-to-top" id="back-to-top" type="button" aria-label="Nach oben scrollen">↑ Nach oben</button>

  <script>
{js_text}
  </script>
</body>
</html>
"""

    expected_svgs = len(list(ASSETS_DIR.glob("fig-*.svg")))
    validate_compiled_html(full_html, expected_svgs)

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    HTML_OUT.write_text(full_html, encoding="utf-8")

    return {
        "html_path": str(HTML_OUT),
        "html_bytes": HTML_OUT.stat().st_size,
        "total_words": total_words,
        "figure_count": len(embedded_figures),
        "word_counts": word_counts,
        "figures": embedded_figures,
    }


def build_pdf() -> Dict[str, object]:
    """Erzeugt das druckfertige A4-PDF aus der HTML-Ausgabe via Headless Chrome."""
    if not HTML_OUT.exists():
        raise FileNotFoundError(f"HTML-Ausgabe fehlt: {HTML_OUT}")
    if not CHROME_BIN.exists():
        raise FileNotFoundError(f"Headless Chrome nicht gefunden unter {CHROME_BIN}")

    cmd = [
        str(CHROME_BIN),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not PDF_OUT.exists():
        raise RuntimeError(
            f"PDF-Erzeugung via Chrome fehlgeschlagen (rc={res.returncode}): {res.stderr}"
        )

    page_count = -1
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(PDF_OUT))
        page_count = len(reader.pages)
    except Exception:
        info = subprocess.run(
            ["pdfinfo", str(PDF_OUT)], capture_output=True, text=True, check=False
        )
        m = re.search(r"Pages:\s+(\d+)", info.stdout)
        if m:
            page_count = int(m.group(1))

    return {
        "pdf_path": str(PDF_OUT),
        "pdf_bytes": PDF_OUT.stat().st_size,
        "pdf_pages": page_count,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Baut die eigenständige HTML- und A4-PDF-Ausgabe des Nexus-Praxisleitfadens."
    )
    parser.add_argument(
        "--pdf",
        action="store_true",
        help="Erzeugt zusätzlich das druckfertige A4-PDF via Headless Chrome.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Gibt die Build-Zusammenfassung als JSON aus.",
    )
    args = parser.parse_args()

    summary = build_html()
    if args.pdf:
        summary.update(build_pdf())

    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"HTML erzeugt: {summary['html_path']} ({summary['html_bytes']:,} Bytes)")
        print(
            f"Wörter gesamt: {summary['total_words']:,} | Eingebettete SVG-Abbildungen: {summary['figure_count']}"
        )
        for item in summary["word_counts"]:
            print(f"  {item['file']:48s} {item['words']:5d} Wörter")
        if "pdf_path" in summary:
            print(
                f"PDF erzeugt:  {summary['pdf_path']} "
                f"({summary['pdf_bytes']:,} Bytes, {summary['pdf_pages']} Seiten)"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
