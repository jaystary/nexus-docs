#!/usr/bin/env python3
"""Compile the standalone HTML and print-ready PDF Nexus Architecture Book.

Zero network calls. Uses stdlib + locally installed markdown_it.
Resolves all paths relative to the architecture-book root directory.

Usage:
    python3 build_book.py            # build standalone HTML
    python3 build_book.py --pdf      # build standalone HTML + print-ready PDF
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import pathlib
import re
import subprocess
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from markdown_it import MarkdownIt

BOOK_DIR = pathlib.Path(__file__).resolve().parent.parent
CHAPTERS_DIR = BOOK_DIR / "chapters"
ASSETS_DIR = BOOK_DIR / "assets"
DIST_DIR = BOOK_DIR / "dist"
HTML_OUT = DIST_DIR / "nexus-architecture-book.html"
PDF_OUT = DIST_DIR / "nexus-architecture-book.pdf"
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
            part_label="Front Matter",
            short_label="Preface & TOC",
            running_title="Preface, Reading Paths & Table of Contents",
        ),
        DocSpec(
            doc_id="ch-01",
            filename="01-what-nexus-is-and-does.md",
            path=CHAPTERS_DIR / "01-what-nexus-is-and-does.md",
            kind="chapter",
            part_label="Part I · Foundations and Verification Methods",
            short_label="01 · What Nexus Is and Does",
            running_title="Chapter 01 · What Nexus Is and What It Does",
        ),
        DocSpec(
            doc_id="ch-02",
            filename="02-methods-techniques-and-why.md",
            path=CHAPTERS_DIR / "02-methods-techniques-and-why.md",
            kind="chapter",
            part_label="Part I · Foundations and Verification Methods",
            short_label="02 · Methods & Formal Techniques",
            running_title="Chapter 02 · Methods, Formal Techniques, and Why We Use Them",
        ),
        DocSpec(
            doc_id="ch-03",
            filename="03-kernel-state-machine-and-authority.md",
            path=CHAPTERS_DIR / "03-kernel-state-machine-and-authority.md",
            kind="chapter",
            part_label="Part II · The Deterministic Nexus Kernel (nexus_v2)",
            short_label="03 · Kernel State Machine & Authority",
            running_title="Chapter 03 · Kernel State Machine, Runs, Holds, and Authority",
        ),
        DocSpec(
            doc_id="ch-04",
            filename="04-kernel-rules-obligations-and-persistence.md",
            path=CHAPTERS_DIR / "04-kernel-rules-obligations-and-persistence.md",
            kind="chapter",
            part_label="Part II · The Deterministic Nexus Kernel (nexus_v2)",
            short_label="04 · Rules, Obligations & Persistence",
            running_title="Chapter 04 · Rule Evaluation, Obligations, and Sealed Persistence",
        ),
        DocSpec(
            doc_id="ch-05",
            filename="05-enterprise-ontology-and-capabilities.md",
            path=CHAPTERS_DIR / "05-enterprise-ontology-and-capabilities.md",
            kind="chapter",
            part_label="Part III · Enterprise Domain Model & Surfaces (nexus-enterprise)",
            short_label="05 · Enterprise Ontology & Capabilities",
            running_title="Chapter 05 · Enterprise Domain Model, Ontology, and Capabilities",
        ),
        DocSpec(
            doc_id="ch-06",
            filename="06-human-and-agent-surfaces.md",
            path=CHAPTERS_DIR / "06-human-and-agent-surfaces.md",
            kind="chapter",
            part_label="Part III · Enterprise Domain Model & Surfaces (nexus-enterprise)",
            short_label="06 · Human & Agent Surfaces",
            running_title="Chapter 06 · Human and Agent Surfaces",
        ),
        DocSpec(
            doc_id="ch-07",
            filename="07-normen-pipeline-and-oscal-provenance.md",
            path=CHAPTERS_DIR / "07-normen-pipeline-and-oscal-provenance.md",
            kind="chapter",
            part_label="Part IV · Normative Compiler & Rule Governance (nexus-normen)",
            short_label="07 · Normen Pipeline & OSCAL",
            running_title="Chapter 07 · From Law to Signed Rule: The nexus-normen Pipeline",
        ),
        DocSpec(
            doc_id="ch-08",
            filename="08-rule-store-effective-lens-and-governance.md",
            path=CHAPTERS_DIR / "08-rule-store-effective-lens-and-governance.md",
            kind="chapter",
            part_label="Part IV · Normative Compiler & Rule Governance (nexus-normen)",
            short_label="08 · Rule Store & 4-Hold Governance",
            running_title="Chapter 08 · Rule Store, Effective Norm Lens, and 4-Hold Governance",
        ),
        DocSpec(
            doc_id="ch-09",
            filename="09-workspaces-isolation-and-dev-surfaces.md",
            path=CHAPTERS_DIR / "09-workspaces-isolation-and-dev-surfaces.md",
            kind="chapter",
            part_label="Part V · Workspace Isolation & AWS Cloud Base",
            short_label="09 · Workspaces & Dev Surfaces",
            running_title="Chapter 09 · Workspaces, Isolation Boundaries, and Developer Surfaces",
        ),
        DocSpec(
            doc_id="ch-10",
            filename="10-infrastructure-key-custody-and-verification.md",
            path=CHAPTERS_DIR / "10-infrastructure-key-custody-and-verification.md",
            kind="chapter",
            part_label="Part V · Workspace Isolation & AWS Cloud Base",
            short_label="10 · Infrastructure & Verification",
            running_title="Chapter 10 · Infrastructure, Key Custody, and Verification",
        ),
        DocSpec(
            doc_id="appendix-a",
            filename="appendix-a-glossary.md",
            path=CHAPTERS_DIR / "appendix-a-glossary.md",
            kind="appendix",
            part_label="Appendices · Reference Glossary & Evidence Matrix",
            short_label="Appendix A · Technical Names & Glossary",
            running_title="Appendix A · Registered Technical Names & ASD-STE100 Glossary",
        ),
        DocSpec(
            doc_id="appendix-b",
            filename="appendix-b-reference-matrix.md",
            path=CHAPTERS_DIR / "appendix-b-reference-matrix.md",
            kind="appendix",
            part_label="Appendices · Reference Glossary & Evidence Matrix",
            short_label="Appendix B · Reference & Evidence Matrix",
            running_title="Appendix B · Cross-Repository Reference & Verification Matrix",
        ),
    ]


def github_slug(text: str) -> str:
    """Produce GitHub-flavored Markdown heading slugs."""
    plain = re.sub(r"<[^>]+>", "", text)
    plain = html_lib.unescape(plain)
    plain = plain.replace("`", "")
    # Strip LaTeX dollar signs if present
    plain = plain.replace("$", "")
    plain = plain.strip().lower()
    # Replace whitespace with hyphens
    plain = re.sub(r"\s+", "-", plain)
    # Remove punctuation other than ASCII alnum, unicode letters, hyphen, underscore
    plain = re.sub(r"[^a-z0-9\u00c0-\u024f\-_]", "", plain)
    return plain


def format_inline_math(text: str) -> str:
    """Format known short LaTeX math expressions cleanly without external scripts."""
    replacements = {
        "$O(V+E)$": '<span class="math"><em>O</em>(<em>V</em> + <em>E</em>)</span>',
        "$I_j = [d_j, d_{j+1})$": (
            '<span class="math"><em>I</em><sub><em>j</em></sub> = '
            '[<em>d</em><sub><em>j</em></sub>, <em>d</em><sub><em>j</em>+1</sub>)</span>'
        ),
        "$G$": '<span class="math"><em>G</em></span>',
        "$H$": '<span class="math"><em>H</em></span>',
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text


def scope_css_block(css_text: str, scope_id: str) -> str:
    """Prefix every CSS selector inside an inline SVG <style> block with #<scope_id>."""
    out_rules: List[str] = []
    # Remove CSS comments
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
    """Inline an SVG file with isolated IDs and scoped <style> selectors."""
    raw = svg_path.read_text(encoding="utf-8")
    # Remove XML declaration and leading comments before <svg
    raw = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", raw, flags=re.S)
    svg_start = raw.find("<svg")
    if svg_start == -1:
        raise ValueError(f"Missing <svg> root in {svg_path}")
    raw = raw[svg_start:].strip()

    scope_id = f"svg-fig-{fig_num}"
    id_prefix = f"f{fig_num}-"

    # Extract opening <svg ...> tag vs inner body
    open_match = re.match(r"<svg\b([^>]*)>", raw, flags=re.S)
    if not open_match:
        raise ValueError(f"Malformed <svg> tag in {svg_path}")
    open_attrs = open_match.group(1)
    inner = raw[open_match.end() :]

    # Collect all internal id="..." definitions inside the SVG body
    internal_ids = set(re.findall(r'\bid="([^"]+)"', inner))

    # Rewrite id definitions inside body
    if internal_ids:
        def repl_id(m: re.Match) -> str:
            val = m.group(1)
            return f'id="{id_prefix}{val}"'

        inner = re.sub(r'\bid="([^"]+)"', repl_id, inner)

        # Rewrite url(#id), href="#id", xlink:href="#id"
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

        # Rewrite aria-labelledby / aria-describedby ID lists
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

    # Scope <style> blocks inside SVG body
    def repl_style(m: re.Match) -> str:
        scoped = scope_css_block(m.group(1), scope_id)
        return f"<style>\n      {scoped}\n    </style>"

    inner = re.sub(r"<style[^>]*>(.*?)</style>", repl_style, inner, flags=re.S)

    # Clean root <svg> attributes: preserve viewBox & xmlns, strip fixed pixel width/height
    vb_match = re.search(r'\bviewBox="([^"]+)"', open_attrs)
    w_match = re.search(r'\bwidth="([^"]+)"', open_attrs)
    h_match = re.search(r'\bheight="([^"]+)"', open_attrs)
    viewbox = vb_match.group(1) if vb_match else (
        f"0 0 {w_match.group(1) if w_match else '1200'} {h_match.group(1) if h_match else '800'}"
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
    """Rewrite inter-chapter Markdown links to single-page internal anchors."""

    def repl_href(m: re.Match) -> str:
        href = m.group(1)
        if href.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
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
    """Turn Figure 01..13 labels in README's List of Figures into internal links."""
    return re.sub(
        r"<td>Figure (\d{2})</td>",
        r'<td><a class="fig-ref-link" href="#fig-\1">Figure \1</a></td>',
        front_html,
    )


def render_document(
    spec: DocSpec,
    md: MarkdownIt,
    filename_to_doc_id: Dict[str, str],
    used_ids: set,
    embedded_figures: List[Dict[str, str]],
) -> Tuple[str, str, List[Tuple[str, str]], int]:
    """Render one Markdown file into publication HTML.

    Returns: (chapter_h1_title, body_html, h2_toc_entries, word_count)
    """
    raw_md = spec.path.read_text(encoding="utf-8")
    word_count = len(raw_md.split())

    # Extract H1 title and strip leading H1 from markdown body (we render custom header)
    h1_match = re.match(r"^#\s+(.+?)\s*\n+", raw_md)
    h1_title = h1_match.group(1).strip() if h1_match else spec.short_label
    body_md = raw_md[h1_match.end() :] if h1_match else raw_md

    # Convert markdown to HTML
    body_html = md.render(body_md)

    # Format short inline math outside <code> spans
    code_stash: List[str] = []

    def stash_code(m: re.Match) -> str:
        code_stash.append(m.group(0))
        return f"@@CODE_STASH_{len(code_stash) - 1}@@"

    body_html = re.sub(
        r"<(pre|code)\b[^>]*>.*?</\1>", stash_code, body_html, flags=re.S
    )
    body_html = format_inline_math(body_html)
    for idx, chunk in enumerate(code_stash):
        body_html = body_html.replace(f"@@CODE_STASH_{idx}@@", chunk)

    # Rewrite relative .md links to internal #anchors
    body_html = rewrite_links(body_html, filename_to_doc_id)

    # Linkify Figure 01..13 in front-matter List of Figures table
    if spec.kind == "front":
        body_html = enhance_list_of_figures(body_html)

    # Assign deterministic GitHub-style IDs to h2, h3, h4 and collect h2 entries for sidebar TOC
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
        return f'<{tag} id="{slug}">{inner}<a class="heading-anchor" href="#{slug}" aria-label="Link to section">#</a></{tag}>'

    body_html = re.sub(
        r"<(h[234])>(.*?)</\1>", add_heading_id, body_html, flags=re.S
    )

    # Style chapter overview callout blockquotes
    def style_blockquote(m: re.Match) -> str:
        inner = m.group(1)
        if "What This Chapter Covers" in inner:
            return f'<aside class="callout callout-overview">{inner}</aside>'
        return f'<blockquote class="callout callout-note">{inner}</blockquote>'

    body_html = re.sub(
        r"<blockquote>(.*?)</blockquote>", style_blockquote, body_html, flags=re.S
    )

    # Embed inline SVG figures paired with their italicized caption paragraph
    fig_pattern = re.compile(
        r'<p><img\s+src="([^"]*fig-(\d{2})[^"]*\.svg)"\s+alt="([^"]*)"\s*/?></p>'
        r'(?:\s*<p><em>(.*?)</em></p>)?',
        flags=re.S,
    )

    def embed_figure(m: re.Match) -> str:
        src_rel = html_lib.unescape(m.group(1))
        fig_num = m.group(2)
        alt_text = html_lib.unescape(m.group(3))
        caption_html = m.group(4)
        svg_name = pathlib.Path(src_rel).name
        svg_path = ASSETS_DIR / svg_name
        if not svg_path.exists():
            raise FileNotFoundError(f"Missing SVG figure: {svg_path}")
        inline_svg = load_and_scope_svg(svg_path, fig_num, alt_text)
        fig_id = f"fig-{fig_num}"
        used_ids.add(fig_id)

        if caption_html:
            # Bold the "Figure XX:" prefix
            cap_formatted = re.sub(
                r"^(Figure\s+\d{2}:)", r"<strong>\1</strong>", caption_html.strip()
            )
        else:
            cap_formatted = f"<strong>Figure {fig_num}:</strong> {html_lib.escape(alt_text)}"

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

    # Wrap tables with responsive container + classify compact vs multi-page long tables
    def add_path_wbr(cell_html: str) -> str:
        # Allow clean path/identifier line wrapping after '/' inside table <code> spans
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
        classes.append("table-compact" if row_count <= 10 else "table-long")
        if col_count >= 5:
            classes.append("table-wide")
        return f'<div class="{" ".join(classes)}">{tbl}</div>'

    body_html = re.sub(r"<table>.*?</table>", wrap_table, body_html, flags=re.S)

    # Style fenced code blocks
    body_html = re.sub(
        r'<pre><code(?:\s+class="language-([^"]*)")?>',
        lambda m: (
            f'<pre class="code-block" data-lang="{m.group(1) or "text"}">'
            f'<code class="language-{m.group(1) or "text"}">'
        ),
        body_html,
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
            chunks.append(f'  <details class="toc-chapter"{is_open} data-doc="{spec.doc_id}">')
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
    """Generate per-section @page rules so Chrome print shows chapter running headers."""
    rules: List[str] = []
    for spec in specs:
        page_name = f"sec-{spec.doc_id}"
        safe_title = spec.running_title.replace("\\", "\\\\").replace('"', '\\"')
        rules.append(
            f"""  @page {page_name} {{
    @top-left {{
      content: "THE NEXUS ARCHITECTURE BOOK";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 6.8pt;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: #64748b;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2.5pt;
      margin-bottom: 5pt;
    }}
    @top-right {{
      content: "{safe_title}";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 6.9pt;
      font-weight: 500;
      color: #475569;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2.5pt;
      margin-bottom: 5pt;
    }}
    @bottom-left {{
      content: "Verified Baseline 2026-12-04  ·  ASD-STE100 Controlled Technical English";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 6.8pt;
      color: #64748b;
      border-top: 0.5pt solid #cbd5e1;
      padding-top: 2.5pt;
      margin-top: 4pt;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7pt;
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
  <div class="cover-top-bar">
    <span class="cover-eyebrow">ARCHITECTURE MONOGRAPH · FIVE-REPOSITORY TECHNICAL REFERENCE</span>
    <span class="cover-badge">VERIFIED BASELINE 2026-12-04</span>
  </div>
  <div class="cover-accent-rule"></div>
  <h1 class="cover-title">The Nexus Architecture Book</h1>
  <p class="cover-subtitle">
    Deterministic Execution, Machine-Checked Verification, Normative Rule Compilation,
    and Multi-Tenant Cloud Isolation Across Five Independent Repositories
  </p>

  <div class="cover-pillars">
    <div class="pillar-card">
      <div class="pillar-num">Part I–II</div>
      <div class="pillar-name">Deterministic Kernel</div>
      <div class="pillar-desc"><code>nexus_v2</code> pure <code>no_std</code> core, 829 Lean 4 model theorems (458 required), 47 Kani proofs, Hold v3 WebAuthn, Store-2 <code>AuthEpoch</code> &amp; 4-bucket org-auth, sealed PG18 journal, C2SP &amp; SCITT evidence.</div>
    </div>
    <div class="pillar-card">
      <div class="pillar-num">Part III</div>
      <div class="pillar-name">Enterprise Surfaces</div>
      <div class="pillar-desc"><code>nexus-enterprise</code> Tier-3 RDF/SHACL ontology, 22/22 bound capabilities, 48 rule sets, Rule-1 neutral Werkbank with 5-tab <code>/mitglieder</code> &amp; WYSIWYS Hold v3, 45-route BFF, DPoP MCP &amp; Standing-Only OBO.</div>
    </div>
    <div class="pillar-card">
      <div class="pillar-num">Part IV</div>
      <div class="pillar-name">Normative Compiler</div>
      <div class="pillar-desc"><code>nexus-normen</code> zero-egress extraction, OSCAL 1.2.3 provenance, dual-solver Z3/cvc5 Pflichten, Store-1 FORCE RLS, live N21 <code>e_auth</code> SPIFFE mTLS &amp; 4-Hold governance.</div>
    </div>
    <div class="pillar-card">
      <div class="pillar-num">Part V</div>
      <div class="pillar-name">Workspaces &amp; Cloud</div>
      <div class="pillar-desc"><code>nexus-workspaces</code> &amp; <code>nexus_iac</code> vCluster Streams, 17 CEL policies, 15 Kani proofs, B3A partition lock, Forgejo push-reconciler, Kata, Unkernel/Wisp, <code>host-chart 0.1.57</code>, SPIRE &amp; KMS-DEK custody.</div>
    </div>
  </div>

  <div class="cover-baseline-box">
    <div class="cover-baseline-hdr">Frozen Five-Repository Verification Baseline (2026-12-04)</div>
    <div class="baseline-grid">
      <div><span class="repo-k">nexus_v2</span><code>0e625a6</code></div>
      <div><span class="repo-k">nexus-enterprise</span><code>7f4f8f5</code></div>
      <div><span class="repo-k">nexus-normen</span><code>e9993bb</code></div>
      <div><span class="repo-k">nexus-workspaces</span><code>b7dbe6f</code></div>
      <div><span class="repo-k">nexus_iac</span><code>d1f0178</code></div>
    </div>
  </div>

  <div class="cover-meta-grid">
    <div class="meta-item">
      <span class="meta-label">Scope</span>
      <span class="meta-value">10 Chapters · 2 Appendices</span>
    </div>
    <div class="meta-item">
      <span class="meta-label">Architecture Figures</span>
      <span class="meta-value">{figure_count} Inline Vector SVGs</span>
    </div>
    <div class="meta-item">
      <span class="meta-label">Length</span>
      <span class="meta-value">{total_words:,} Words</span>
    </div>
    <div class="meta-item">
      <span class="meta-label">Prose Standard</span>
      <span class="meta-value">ASD-STE100 · 0 Lint Errors</span>
    </div>
  </div>

  <div class="cover-footer-note">
    Independent Architecture Review: 3 full-book verification rounds + full remediation closure · 0 MUST-FIX · 0 SHOULD-FIX · 12/12 baseline diagrams verified; Figure 13 added post-baseline.
    Every chapter separates machine-checked proofs from bounded checks, solver decisions, deterministic tests, and explicit unverified boundaries (Appendix B.6).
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
    # Split "Chapter 01: Title" or "Appendix A: Title" cleanly
    kicker = spec.part_label
    badge = ""
    display_title = h1_title
    m = re.match(r"^(Chapter\s+\d{2}|Appendix\s+[AB]):\s*(.+)$", h1_title)
    if m:
        badge = m.group(1)
        display_title = m.group(2)
    elif spec.kind == "front":
        badge = "Front Matter"
        display_title = "Preface, Reading Paths & Table of Contents"

    part_banner = ""
    if is_part_start and spec.kind in ("chapter", "appendix"):
        part_banner = f'<div class="part-ribbon">{html_lib.escape(kicker)}</div>'

    nav_links: List[str] = []
    if prev_spec:
        nav_links.append(
            f'<a class="chapter-nav-btn prev" href="#{prev_spec.doc_id}">'
            f'<span class="nav-dir">← Previous</span>'
            f'<span class="nav-title">{html_lib.escape(prev_spec.short_label)}</span></a>'
        )
    else:
        nav_links.append("<span></span>")
    if next_spec:
        nav_links.append(
            f'<a class="chapter-nav-btn next" href="#{next_spec.doc_id}">'
            f'<span class="nav-dir">Next →</span>'
            f'<span class="nav-title">{html_lib.escape(next_spec.short_label)}</span></a>'
        )
    else:
        nav_links.append("<span></span>")

    part_inline_html = (
        f'<span class="chapter-part-inline">{html_lib.escape(kicker)}</span>'
        if badge.lower() != kicker.lower()
        else ""
    )

    # Hoist leading chapter overview callout above the multi-column chapter-body
    # so chapter header + overview box always stay cleanly attached in print.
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
  <nav class="chapter-pager" aria-label="Chapter navigation">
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
  --border: #e2e8f0;
  --border-strong: #cbd5e1;
  --code-bg: #f1f5f9;
  --code-text: #0f172a;
  --table-head-bg: #0f2942;
  --table-head-text: #f8fafc;
  --table-stripe: #f8fafc;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 16px rgba(15, 23, 42, 0.08);
  --sidebar-w: 296px;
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
  line-height: 1.62;
  transition: background-color 0.2s ease, color 0.2s ease;
}}

/* Reading progress bar */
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

/* Sidebar TOC */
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
  font-size: 0.94rem;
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
  font-size: 0.75rem;
  font-weight: 600;
  padding: 5px 8px;
  border-radius: 6px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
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
  font-size: 0.67rem;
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

/* Floating reopen button when sidebar is collapsed */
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

/* Main content shell */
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

/* Cover Page */
.book-cover {{
  background: linear-gradient(155deg, var(--bg-subtle) 0%, var(--bg) 60%, var(--accent-soft) 100%);
  border: 1px solid var(--border);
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
  letter-spacing: 0.1em;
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
  font-size: 2.55rem;
  font-weight: 800;
  line-height: 1.12;
  letter-spacing: -0.025em;
  margin: 0 0 14px;
  color: var(--text);
}}

.cover-subtitle {{
  font-size: 1.08rem;
  line-height: 1.5;
  color: var(--text-secondary);
  margin: 0 0 28px;
  max-width: 720px;
}}

.cover-pillars {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 24px;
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
  letter-spacing: 0.08em;
  color: var(--accent);
}}

.pillar-name {{
  font-family: var(--font-display);
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--text);
  margin: 2px 0 4px;
}}

.pillar-desc {{
  font-size: 0.8rem;
  line-height: 1.45;
  color: var(--text-secondary);
}}

.cover-baseline-box {{
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 12px 16px;
  margin-bottom: 20px;
}}

.cover-baseline-hdr {{
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: var(--text-muted);
  margin-bottom: 8px;
}}

.baseline-grid {{
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 8px;
}}

.baseline-grid > div {{
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 6px 8px;
  background: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 6px;
}}

.repo-k {{
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--text-secondary);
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

/* Chapters */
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
  letter-spacing: 0.09em;
  color: #ffffff;
  background: var(--accent);
  padding: 4px 10px;
  border-radius: 4px;
  margin-bottom: 12px;
}}

.chapter-header {{
  margin-bottom: 22px;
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

/* Typography inside chapter body */
.chapter-body h2 {{
  font-family: var(--font-display);
  font-size: 1.32rem;
  font-weight: 700;
  line-height: 1.28;
  letter-spacing: -0.015em;
  color: var(--text);
  margin: 1.9em 0 0.65em;
  padding-bottom: 5px;
  border-bottom: 1px solid var(--border);
}}

.chapter-body h3 {{
  font-family: var(--font-display);
  font-size: 1.07rem;
  font-weight: 700;
  line-height: 1.32;
  color: var(--text);
  margin: 1.45em 0 0.45em;
}}

.chapter-body h4 {{
  font-size: 0.96rem;
  font-weight: 700;
  color: var(--text-secondary);
  margin: 1.2em 0 0.35em;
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

.math {{
  font-family: Georgia, "Times New Roman", serif;
  font-size: 1.02em;
  white-space: nowrap;
}}

/* Callouts */
.callout {{
  margin: 0 0 1.4em;
  padding: 14px 18px;
  border-radius: 8px;
  border: 1px solid var(--accent-border);
  border-left: 4px solid var(--accent);
  background: var(--accent-soft);
}}

.callout-overview > p:first-child {{
  margin: 0 0 0.55em;
  font-size: 0.86rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--accent-strong);
}}

.callout-overview ul {{
  margin: 0;
  padding-left: 1.4em;
  font-size: 0.92rem;
  line-height: 1.52;
}}

.callout-overview li {{
  margin-bottom: 0.3em;
}}

.callout-overview li:last-child {{
  margin-bottom: 0;
}}

/* Tables */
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
  font-size: 0.84rem;
  line-height: 1.45;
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
  min-width: 96px;
}}

.table-wrap tbody tr:last-child td {{
  border-bottom: none;
}}

.table-wrap tbody tr:nth-child(even) {{
  background: var(--table-stripe);
}}

.table-wrap code {{
  font-size: 0.82em;
  padding: 0.08em 0.28em;
}}

/* Figures */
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

/* Prev/Next Pager */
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

/* Back to top */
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

/* Responsive (screen only — never trigger on print A4 width) */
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
  .baseline-grid {{
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }}
}}

/* =====================================================================
   PRINT / PUBLICATION PDF LAYOUT (A4, Architect & Tech-Lead Monograph)
   ===================================================================== */
@media print {{
  @page {{
    size: A4 portrait;
    margin: 12mm 11mm 12.5mm 11mm;
    @top-left {{
      content: "THE NEXUS ARCHITECTURE BOOK";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 6.8pt;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: #64748b;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2.5pt;
      margin-bottom: 5pt;
    }}
    @top-right {{
      content: "Verified Baseline 2026-12-04";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 6.8pt;
      color: #475569;
      border-bottom: 0.5pt solid #cbd5e1;
      padding-bottom: 2.5pt;
      margin-bottom: 5pt;
    }}
    @bottom-left {{
      content: "Verified Baseline 2026-12-04  ·  ASD-STE100 Controlled Technical English";
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 6.8pt;
      color: #64748b;
      border-top: 0.5pt solid #cbd5e1;
      padding-top: 2.5pt;
      margin-top: 4pt;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      font-size: 7pt;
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

  /* Force crisp publication light palette + embeddable TrueType print fonts */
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
    font-size: 7.25pt;
  }}

  body {{
    background: #ffffff !important;
    color: #0f172a !important;
    font-family: var(--font-sans);
    line-height: 1.29;
  }}

  .book-main {{
    margin: 0 !important;
    padding: 0 !important;
  }}

  .book-container {{
    max-width: none !important;
    width: 100% !important;
  }}

  /* Full-page executive cover on Page 1 (pure vector, zero raster gradient) */
  .book-cover {{
    min-height: 262mm;
    background: #f8fafc !important;
    border: 1pt solid #cbd5e1;
    border-top: 5pt solid #0f4c81;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 18mm 14mm 14mm;
    margin: 0;
    border-radius: 4pt;
    box-shadow: none;
    break-after: page;
    page-break-after: always;
  }}

  .cover-title {{
    font-size: 28pt;
    margin: 6pt 0 10pt;
  }}

  .cover-subtitle {{
    font-size: 11pt;
    margin-bottom: 18pt;
  }}

  .cover-pillars {{
    gap: 8pt;
    margin-bottom: 14pt;
  }}

  .pillar-card {{
    padding: 8.5pt 10pt;
  }}

  .pillar-desc {{
    font-size: 7.9pt;
  }}

  .cover-baseline-box {{
    padding: 9pt 11pt;
    margin-bottom: 12pt;
  }}

  .baseline-grid {{
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 5pt;
  }}

  .cover-meta-grid {{
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 8pt;
    margin-bottom: 12pt;
  }}

  /* Chapter pagination and editorial rhythm */
  .book-chapter {{
    border-top: none;
    padding-top: 0;
    margin-bottom: 0;
    break-before: page;
    page-break-before: always;
  }}

  .part-ribbon {{
    font-size: 6.6pt;
    padding: 2pt 6.5pt;
    margin-bottom: 4pt;
  }}

  .chapter-header {{
    margin-bottom: 7pt;
    padding-bottom: 5pt;
    border-bottom: 1.2pt solid #0f4c81;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .chapter-header-row {{
    margin-bottom: 1.5pt;
  }}

  .chapter-badge, .chapter-part-inline {{
    font-size: 7.2pt;
  }}

  .chapter-title {{
    font-size: 14.8pt;
    line-height: 1.15;
  }}

  /* Two-column technical monograph prose for chapters & front matter; full-width figures/tables/callouts */
  .book-chapter.kind-chapter .chapter-body,
  .book-chapter.kind-front .chapter-body {{
    column-count: 2;
    column-gap: 5.5mm;
    column-fill: auto;
  }}

  .book-chapter.kind-chapter .callout,
  .book-chapter.kind-chapter .diagram-figure,
  .book-chapter.kind-chapter .table-wrap,
  .book-chapter.kind-chapter pre.code-block,
  .book-chapter.kind-front .table-wrap {{
    column-span: all;
  }}

  .chapter-body hr {{
    display: none;
  }}

  .chapter-body h2 {{
    font-size: 9.1pt;
    margin: 6.5pt 0 2.5pt;
    padding-bottom: 1.5pt;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .chapter-body h3 {{
    font-size: 8pt;
    margin: 4.8pt 0 1.5pt;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .chapter-body h4 {{
    font-size: 7.5pt;
    margin: 4pt 0 1.2pt;
    break-after: avoid;
    page-break-after: avoid;
  }}

  /* Keep Front Matter (Preface, TOC, List of Figures) crisp on one balanced spread */
  .book-chapter.kind-front .chapter-header {{
    margin-bottom: 5pt;
    padding-bottom: 3.5pt;
  }}

  .book-chapter.kind-front .chapter-title {{
    font-size: 13.5pt;
  }}

  .book-chapter.kind-front .chapter-body {{
    font-size: 6.85pt;
    line-height: 1.23;
  }}

  .book-chapter.kind-front .chapter-body h2 {{
    font-size: 8.4pt;
    margin: 4.5pt 0 2pt;
  }}

  .book-chapter.kind-front .chapter-body h3 {{
    font-size: 7.4pt;
    margin: 3.5pt 0 1pt;
  }}

  .book-chapter.kind-front .chapter-body p {{
    margin-bottom: 2.2pt;
  }}

  .book-chapter.kind-front .chapter-body ul,
  .book-chapter.kind-front .chapter-body ol {{
    margin-bottom: 2.5pt;
  }}

  .book-chapter.kind-front .chapter-body li {{
    margin-bottom: 0.8pt;
  }}

  .book-chapter.kind-front .table-wrap {{
    margin: 2.5pt 0 0;
  }}

  .book-chapter.kind-front .table-wrap table {{
    font-size: 5.95pt;
    line-height: 1.15;
  }}

  .book-chapter.kind-front .table-wrap th,
  .book-chapter.kind-front .table-wrap td {{
    padding: 1.6pt 3.5pt;
  }}

  .book-chapter.kind-front .table-wrap td:nth-child(1),
  .book-chapter.kind-front .table-wrap td:nth-child(3) {{
    white-space: nowrap;
    min-width: 0;
  }}

  .chapter-body p {{
    margin: 0 0 3.2pt;
    orphans: 3;
    widows: 3;
  }}

  .chapter-body ul,
  .chapter-body ol {{
    margin: 0 0 3.5pt;
    padding-left: 11.5pt;
  }}

  .chapter-body li {{
    margin-bottom: 1.2pt;
  }}

  .chapter-body a {{
    color: #0f4c81;
    text-decoration: none;
  }}

  .book-chapter code {{
    font-size: 6.65pt;
    background: #eef2f6;
    border: none;
    padding: 0.2pt 1.8pt;
    border-radius: 2pt;
  }}

  .chapter-body pre.code-block {{
    padding: 4pt 7pt;
    margin: 4pt 0 5pt;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .chapter-body pre.code-block code {{
    font-size: 6.5pt;
    background: transparent;
  }}

  .callout {{
    padding: 4.5pt 8pt;
    margin: 0 0 5.5pt;
    border-radius: 3.5pt;
    break-inside: avoid;
    page-break-inside: avoid;
    break-after: avoid;
    page-break-after: avoid;
  }}

  .callout-overview > p:first-child {{
    font-size: 6.9pt;
    margin-bottom: 2pt;
  }}

  .callout-overview ul {{
    font-size: 7.05pt;
    line-height: 1.28;
  }}

  /* Print tables: crisp, dense, repeating headers, zero clipped outer boxes */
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
    font-size: 6.4pt;
    line-height: 1.2;
    border: 0.5pt solid #94a3b8;
  }}

  .table-wrap.table-wide table {{
    font-size: 6.15pt;
    line-height: 1.18;
  }}

  .book-chapter.kind-appendix .table-wrap table {{
    font-size: 6.05pt;
    line-height: 1.17;
  }}

  .table-wrap thead {{
    display: table-header-group;
  }}

  .table-wrap tr {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .table-wrap thead th {{
    padding: 2.6pt 3.8pt;
    border: 0.5pt solid #1e3a5f;
  }}

  .table-wrap thead th code {{
    font-size: 5.8pt;
    background: rgba(255, 255, 255, 0.16);
    color: #ffffff;
    border: none;
  }}

  .table-wrap tbody td {{
    padding: 2pt 3.8pt;
    border: 0.45pt solid #cbd5e1;
    overflow-wrap: break-word;
    word-break: normal;
  }}

  .table-wrap tbody td:first-child {{
    min-width: 68pt;
  }}

  .table-wrap code {{
    font-size: 5.85pt;
    padding: 0.15pt 1.3pt;
    background: #eef2f6;
    border: none;
    word-break: normal;
    overflow-wrap: break-word;
  }}

  /* Print figures: vector sharp, never split from caption */
  .diagram-figure {{
    margin: 5pt 0 6.5pt;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .svg-frame {{
    padding: 4pt;
    border-radius: 3.5pt;
    border: 0.6pt solid #cbd5e1;
    box-shadow: none;
  }}

  .embedded-diagram {{
    width: 100%;
    max-height: 98mm;
    height: auto;
    margin: 0 auto;
  }}

  .diagram-figure figcaption {{
    margin-top: 2.5pt;
    font-size: 6.85pt;
    line-height: 1.25;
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

  // Light default, optional dark mode toggle
  function applyTheme(mode) {
    if (mode === 'dark') {
      root.setAttribute('data-theme', 'dark');
      if (themeBtn) themeBtn.textContent = '☀ Light';
    } else {
      root.removeAttribute('data-theme');
      if (themeBtn) themeBtn.textContent = '☾ Dark';
    }
  }
  applyTheme(safeGet('nexus-book-theme') || 'light');

  if (themeBtn) {
    themeBtn.addEventListener('click', function() {
      const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      safeSet('nexus-book-theme', next);
    });
  }

  // Sidebar collapse / reopen (desktop & mobile)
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

  // TOC filter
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

  // Close mobile drawer when clicking a TOC link
  document.querySelectorAll('.sidebar-nav a').forEach(function(a) {
    a.addEventListener('click', function() {
      if (isMobile()) body.classList.remove('mobile-nav-open');
    });
  });

  // Reading progress & back-to-top visibility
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

  // Scrollspy active TOC highlighting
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
    """Verify zero broken internal links, zero external URLs, and all SVGs embedded."""
    all_ids = set(re.findall(r'\bid="([^"]+)"', full_html))
    broken = []
    for m in re.finditer(r'href="#([^"]+)"', full_html):
        target = m.group(1)
        if target not in all_ids:
            broken.append(target)
    if broken:
        raise RuntimeError(f"Broken internal anchors: {sorted(set(broken))}")

    embedded_svgs = re.findall(r'<svg id="svg-fig-\d{2}"', full_html)
    if len(embedded_svgs) != expected_svg_count:
        raise RuntimeError(
            f"Expected {expected_svg_count} embedded SVGs, found {len(embedded_svgs)}"
        )

    # Confirm zero leftover external stylesheet/script/img links
    if re.search(r'<img\b', full_html):
        raise RuntimeError("Found un-inlined <img> tag in standalone HTML")
    if re.search(r'(?:src|href)="https?://', full_html):
        raise RuntimeError("Found external HTTP resource in standalone HTML")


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
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>The Nexus Architecture Book — Verified Baseline 2026-12-04</title>
  <meta name="description" content="The Nexus Architecture Book documents the design, security boundaries, and verification evidence of the Nexus platform across five repositories.">
  <style>
{css_text}
  </style>
</head>
<body>
  <div class="reading-progress" id="reading-progress" aria-hidden="true"></div>

  <button class="sidebar-reopen" id="sidebar-reopen" type="button" aria-label="Open table of contents">
    ☰ Contents
  </button>

  <aside class="sidebar" aria-label="Table of Contents">
    <div class="sidebar-header">
      <div class="sidebar-brand">
        <div>
          <a class="sidebar-title" href="#cover">Nexus Architecture Book</a>
          <div class="sidebar-sub">Baseline 2026-12-04 · 5 Repos · {len(embedded_figures)} Figures</div>
        </div>
      </div>
      <div class="sidebar-controls">
        <button class="ctrl-btn" id="theme-toggle" type="button" title="Toggle light/dark mode">☾ Dark</button>
        <button class="ctrl-btn" id="print-book" type="button" title="Print or save PDF">⎙ Print</button>
        <button class="ctrl-btn" id="sidebar-collapse" type="button" title="Hide sidebar">✕ Hide</button>
      </div>
      <input class="toc-filter" id="toc-filter" type="search" placeholder="Filter chapters &amp; sections…" aria-label="Filter table of contents">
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

  <button class="back-to-top" id="back-to-top" type="button" aria-label="Back to top">↑ Top</button>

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
    """Generate print-ready PDF from the standalone HTML via headless Chrome."""
    if not HTML_OUT.exists():
        raise FileNotFoundError(f"HTML book missing: {HTML_OUT}")
    if not CHROME_BIN.exists():
        raise FileNotFoundError(f"Headless Chrome not found at {CHROME_BIN}")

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
            f"Chrome PDF generation failed (rc={res.returncode}): {res.stderr}"
        )

    # Count pages using pypdf (or pdfinfo fallback)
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
        description="Build standalone HTML and PDF Nexus Architecture Book."
    )
    parser.add_argument(
        "--pdf",
        action="store_true",
        help="Also generate print-ready PDF via headless Chrome.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output build summary as JSON.",
    )
    args = parser.parse_args()

    summary = build_html()
    if args.pdf:
        summary.update(build_pdf())

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"HTML built: {summary['html_path']} ({summary['html_bytes']:,} bytes)")
        print(
            f"Total words: {summary['total_words']:,} | Embedded SVG figures: {summary['figure_count']}"
        )
        for item in summary["word_counts"]:
            print(f"  {item['file']:54s} {item['words']:5d} words")
        if "pdf_path" in summary:
            print(
                f"PDF built:  {summary['pdf_path']} "
                f"({summary['pdf_bytes']:,} bytes, {summary['pdf_pages']} pages)"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
