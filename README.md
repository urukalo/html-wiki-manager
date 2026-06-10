# HTML Wiki Manager (Agent Skill)

A codebase-aware, personal LLM-managed HTML wiki system. It scaffolds and maintains a persistent, compounding, Wikipedia-style HTML knowledge base of your software project where the AI agent does all the reading, writing, cross-referencing, and bookkeeping directly in clean HTML.

Conforms to the [agentskills.io](https://agentskills.io) specification.

---

## 📦 Installation

To install this skill globally or within your current project repository using the GitHub CLI:

```bash
# Install to your current project scope (recommmended)
gh skill install urukalo/html-wiki-manager

# Or install globally to your user scope
gh skill install urukalo/html-wiki-manager --scope user
```

---

## 🛠️ Unified CLI Usage

Once installed, you can invoke the CLI wrapper script directly from the skill folder to manage your project's wiki:

```bash
# 1. Scaffold the vault directory structure and assets
python3 .agents/skills/html-wiki-manager/cli.py init --brand "My Project" --theme violet

# 2. Scan project dependencies, codebase files, config patterns, and open TODOs
python3 .agents/skills/html-wiki-manager/cli.py sync

# 3. Compile markdown documentation under wiki/ to HTML wiki pages
python3 .agents/skills/html-wiki-manager/cli.py build

# 4. Audit internal link integrity, orphan pages, and index mismatches
python3 .agents/skills/html-wiki-manager/cli.py lint

# 5. Start a local preview web server and launch it in your default browser
python3 .agents/skills/html-wiki-manager/cli.py serve --port 8080
```

### Subcommands Reference

*   **`init [--brand BRAND] [--theme THEME] [--path PATH]`**: Bootstraps the `wiki-html` and `wiki` directory structures, initializes HSL-themed CSS, installs client-side scripts, and writes base portal templates.
*   **`sync [--path PATH]`**: Recursively scans files (respecting compiler build exclusions), copies `docs/` and instruction templates, auto-generates monorepo package entities, and rebuilds the search indices.
*   **`build [--brand BRAND] [--path PATH]`**: Translates raw Markdown documents into the custom Wikipedia layout. Auto-discovers the brand name from index headers if omitted.
*   **`lint [--path PATH]`**: Ensures link integrity across all pages with zero orphans and zero index drift.
*   **`serve [--port PORT] [--path PATH]`**: Starts a lightweight HTTP server on the given port (default `8080`) hosting the compiled wiki, opening the homepage in your browser automatically.

---

## 📂 Directory Layout

The skill scaffolds the following directories:

*   **`raw/`**: Contains immutable markdown files, copied codebase guidelines, and raw TODO scans.
*   **`wiki-html/wiki/`**: Contains the compiled HTML pages, stylesheets, search indices, and assets.
*   **`wiki-html/wiki/index.html`**: The main index portal page.
*   **`wiki-html/wiki/log.html`**: Operation activity log.
*   **`wiki-html/wiki/hot.html`**: Active development focus hot cache.
*   **`CLAUDE.md`**: Schema file describing wiki page formatting guidelines.

---

## 📝 License

MIT License.
