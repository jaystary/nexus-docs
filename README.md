# Nexus Documentation

Cross-repository documentation for the Nexus platform (`nexus_v2`, `nexus-enterprise`, `nexus-normen`, `nexus-workspaces`, and `nexus_iac`).

## Architecture Handbook (English)

- **Source & Table of Contents:** [`architecture-book/README.md`](architecture-book/README.md)
- **Chapters:** `architecture-book/chapters/` (10 chapters + Appendices A–B, written in ASD-STE100 English)
- **Diagrams:** `architecture-book/assets/` (12 vector SVG diagrams)
- **Built Artifacts:**
  - [`architecture-book/dist/nexus-architecture-book.html`](architecture-book/dist/nexus-architecture-book.html) — standalone self-contained HTML edition
  - [`architecture-book/dist/nexus-architecture-book.pdf`](architecture-book/dist/nexus-architecture-book.pdf) — print-ready A4 PDF edition

## Executive & Product Owner Guide (Deutsch)

- **Quelle & Inhaltsverzeichnis:** [`executive-guide-de/README.md`](executive-guide-de/README.md)
- **Kapitel:** `executive-guide-de/chapters/` (8 Kapitel + verbindliches Fach-Glossar in kontrolliertem Fachdeutsch, angelehnt an ASD-STE100)
- **Abbildungen:** `executive-guide-de/assets/` (6 Vektor-SVGs)
- **Publikationsdateien:**
  - [`executive-guide-de/dist/nexus-leitfaden-po-geschaeftsfuehrung.html`](executive-guide-de/dist/nexus-leitfaden-po-geschaeftsfuehrung.html) — eigenständige HTML-Ausgabe (responsive, Live-Suche, Hell-/Dunkelmodus)
  - [`executive-guide-de/dist/nexus-leitfaden-po-geschaeftsfuehrung.pdf`](executive-guide-de/dist/nexus-leitfaden-po-geschaeftsfuehrung.pdf) — druckfertige A4-PDF-Ausgabe

## Rebuild & Lint

Both handbooks are linted and built together:

```sh
make lint
make build
```

Individual handbook targets are also available (`make lint-arch`, `make lint-exec`, `make build-arch`, `make build-exec`).
