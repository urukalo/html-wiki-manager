---
name: html-wiki-manager
description: Build, maintain, and query a personal LLM-managed Wikipedia-style HTML wiki directly in a wiki-html/ folder, integrated with your project's codebase.
metadata:
  author: Claude
  version: "2.0.0"
  tags:
    - wiki
    - html
    - wikipedia-style
    - knowledge-management
    - codebase-aware
---

# HTML Wiki Manager

A skill for running a codebase-aware, personal LLM-managed HTML wiki: a persistent, compounding, Wikipedia-style HTML knowledge base where raw sources and codebase metadata are ingested, and the LLM does all the reading, writing, cross-referencing, and bookkeeping directly in premium HTML.

## The Three Layers

1. **`raw/`** — immutable markdown or text sources and codebase scans. The LLM reads from `raw/` but never modifies it. Raw codebase scans, README copies, and system docs are deposited here first.
2. **`wiki-html/`** — beautiful, responsive Wikipedia-style HTML pages the LLM owns entirely.
   - `wiki-html/wiki/index.html` — content catalog by category (updated by `scripts/update_html_index.py`).
   - `wiki-html/wiki/log.html` — chronological operation log (updated by `scripts/append_html_log.py`).
   - `wiki-html/wiki/hot.html` — ~500-word hot cache rewritten entirely after every ingest.
   - `wiki-html/wiki/search-index.js` — CORS-free client-side search index updated on index modifications.
3. **`CLAUDE.md`** (at the wiki root) — the schema. Tells future LLM sessions how this particular wiki is structured, the brand/theme configurations, and the page conventions.

## Category Folders in `wiki-html/wiki/`

- `sources/` — summaries of ingested documents or codebase scans (e.g. `sources/codebase-scan-results.html`).
- `entities/` — components, packages, databases, services, or modules (e.g. `entities/packages-backend.html`).
- `concepts/` — ideas, architectural patterns, terms-of-art, frameworks (e.g. `concepts/offline-sync.html`).
- `notes/` — loose pages, FAQs, or filed-back query answers.
- `reports/` — automated system outputs like codebase metrics, directory indexes, and lint outputs.

## Invariants & Bookkeeping (The 9 Rules)

1. **Write directly in HTML**: Author wiki pages using clean semantic HTML (e.g., `<h2>`, `<p>`, `<ul>`, `<li>`, `<table class="wikitable">`, and `<a class="wiki-link">`).
2. **Use Relative Targets**: Ensure all internal links are relative and point to `.html` destinations (e.g., `<a href="../entities/aws.html">AWS</a>`).
3. **Log Every Operation**: Call `scripts/append_html_log.py` after any ingest/query/lint/sync.
4. **Update the Index**: Call `scripts/update_html_index.py` for every new page. This script also automatically regenerates `search-index.js`.
5. **Wikipedia Infobox**: Every entity and concept should feature a floating table (`<table class="infobox">`) on the right capturing metadata (e.g., Type, Status, Dependencies, Path, Raw Source).
6. **Table of Contents (TOC)**: Pages with 3+ headings must have an inline table of contents.
7. **Rewrite `hot.html`**: Completely rewrite the hot cache file on every ingest or sync.
8. **Client-Side Search**: Embed `<script src="search-index.js"></script>` in templates. Search must work on local files under the `file:///` protocol without CORS errors.
9. **Codebase Links**: Deep-link to codebase files using standard file paths (e.g., `[src/main.ts](file:///absolute/path/to/src/main.ts)`) so the developer can click directly into their IDE.

## Mode Router

Identify which mode applies based on context:

| Mode | Triggers | Description |
|---|---|---|
| **Teach** | "how does this work", "explain html wiki pattern" | Explain the three layers, invariants, and premium HTML design. |
| **Bootstrap** | "set up html wiki", "scaffold wiki-html" | Run `cli.py init` to create folders, style.css, and initial pages. |
| **Codebase-Sync** | "scan codebase", "sync code", "update architecture" | Run `cli.py sync` to index packages, docs, and dependencies. |
| **Ingest** | "add this document", "file this raw source" | Read source from `raw/`, write summary to `wiki-html/wiki/sources/`, and update entities. |
| **Query** | "what does the wiki say about X", "query notes" | Search HTML pages, synthesize an answer, and save to `wiki-html/wiki/notes/` if complex. |
| **Update** | "update these pages", "claims have changed" | Modify multiple HTML pages in-place, adding warning callouts if sources disagree. |
| **Lint** | "check wiki", "integrity audit", "broken links" | Run `cli.py lint` to verify all link paths, identify orphans, and index drift. |
| **Schema-evolve** | "change styling", "new theme", "update CLAUDE.md" | Update parameters in `CLAUDE.md` and rebuild the stylesheet. |

## CLI Entrypoint (cli.py)

The manager is controlled by a unified CLI at `cli.py` supporting the following commands:
- `cli.py init [--brand BRAND] [--theme THEME] [--path PATH]` — Scaffolds the directory structure and stylesheet template.
- `cli.py sync [--path PATH]` — Performs codebase scans, extracts tasks, copies docs, auto-creates package entities, and compiles all pages.
- `cli.py build [--brand BRAND] [--path PATH]` — Compiles all markdown files under `wiki/` to HTML. Auto-discovers the brand if not specified.
- `cli.py lint [--path PATH]` — Run link integrity and index verification.
- `cli.py serve [--port PORT] [--path PATH]` — Starts a local preview server and automatically opens it in the browser.

## Portability & Multi-Project Installation

To use this HTML Wiki Manager in another software project, follow these simple steps:

1. **Copy the Skill**: Copy the entire `html-wiki-manager` directory (including `cli.py` and the `scripts/` directory) to the target project, e.g. at `.agents/skills/html-wiki-manager/`.
2. **Scaffold the Vault**: Run the initialization command to generate folders, style assets, and base files:
   ```bash
   python3 .agents/skills/html-wiki-manager/cli.py init --brand "My Project" --theme violet
   ```
3. **Scan and Index**: Index configuration files, extract comment tasks, copy documentation, and build the portal:
   ```bash
   python3 .agents/skills/html-wiki-manager/cli.py sync
   ```
4. **Preview the Vault**: Start the local preview web server and view it in your browser:
   ```bash
   python3 .agents/skills/html-wiki-manager/cli.py serve
   ```

