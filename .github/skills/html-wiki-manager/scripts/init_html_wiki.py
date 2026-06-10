#!/usr/bin/env python3
"""
init_html_wiki.py — Scaffold a new codebase-aware Wikipedia-style HTML wiki.
"""

import argparse
import sys
from pathlib import Path

# Theme Presets
THEME_HUES = {
    "amber": (24, "95%", "50%"),
    "emerald": (142, "70%", "45%"),
    "indigo": (226, "70%", "55%"),
    "rose": (350, "80%", "55%"),
    "violet": (262, "70%", "55%"),
    "slate": (215, "16%", "47%")
}

DEFAULT_CSS_TEMPLATE = """/* Premium Wikipedia-Style Design System */
:root {{
  --primary-hue: {hue};
  --primary-sat: {sat};
  --primary-lit: {lit};
  
  --font-sans: 'Outfit', 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --font-mono: 'Fira Code', ui-monospace, monospace;
  
  /* Palette Colors */
  --primary-color: hsl(var(--primary-hue), var(--primary-sat), var(--primary-lit));
  --primary-hover: hsl(var(--primary-hue), var(--primary-sat), calc(var(--primary-lit) - 8%));
  --primary-light: hsl(var(--primary-hue), var(--primary-sat), 96%);
  
  --bg-color: #faf9f6;          /* warm paper background */
  --bg-sidebar: #f2f0ea;        /* warm sand sidebar background */
  --text-color: #292524;        /* stone 800 */
  --text-muted: #78716c;        /* stone 500 */
  --border-color: #e7e5e4;      /* stone 200 */
  --border-strong: #d6d3d1;     /* stone 300 */
  --link-color: var(--primary-color);
  --link-visited: hsl(var(--primary-hue), var(--primary-sat), calc(var(--primary-lit) - 15%));
  
  --infobox-bg: #ffffff;
  --toc-bg: #ffffff;
  --card-bg: #ffffff;
  --hover-bg: hsl(var(--primary-hue), var(--primary-sat), 95%);
  --code-bg: #f2f0ea;
  
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 20px;
  --shadow-card: 0 4px 6px -1px rgba(0, 0, 0, 0.04), 0 2px 4px -1px rgba(0, 0, 0, 0.02);
  --shadow-hover: 0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -2px rgba(0, 0, 0, 0.03);
  --transition-base: all 200ms cubic-bezier(.4, 0, .2, 1);
}}

body.dark {{
  --bg-color: #121212;
  --bg-sidebar: #181818;
  --text-color: #e2e8f0;        /* slate 200 */
  --text-muted: #94a3b8;        /* slate 400 */
  --border-color: #2d3748;      /* slate 700 */
  --border-strong: #4a5568;     /* slate 600 */
  --primary-light: hsl(var(--primary-hue), 25%, 15%);
  
  --infobox-bg: #1e1e1e;
  --toc-bg: #1e1e1e;
  --card-bg: #1e1e1e;
  --hover-bg: #2d2d2d;
  --code-bg: #1e1e1e;
  --shadow-card: 0 4px 20px rgba(0, 0, 0, 0.4);
  --shadow-hover: 0 8px 30px rgba(0, 0, 0, 0.5);
}}

body {{
  font-family: var(--font-sans);
  color: var(--text-color);
  background-color: var(--bg-color);
  margin: 0;
  padding: 0;
  display: flex;
  min-height: 100vh;
  transition: var(--transition-base);
}}

a {{
  color: var(--link-color);
  text-decoration: none;
  transition: var(--transition-base);
}}
a:hover {{
  color: var(--primary-hover);
  text-decoration: underline;
}}

/* Sidebar navigation styling */
.sidebar {{
  width: 300px;
  background-color: var(--bg-sidebar);
  border-right: 1px solid var(--border-strong);
  position: fixed;
  top: 0;
  bottom: 0;
  left: 0;
  overflow-y: auto;
  padding: 32px 24px;
  box-sizing: border-box;
}}

.sidebar-brand {{
  font-size: 1.45rem;
  font-weight: 700;
  font-family: 'Outfit', sans-serif;
  margin-bottom: 24px;
  border-bottom: 3px solid var(--primary-color);
  padding-bottom: 12px;
}}
.sidebar-brand a {{
  color: var(--text-color);
}}
.sidebar-brand a:hover {{
  text-decoration: none;
}}

/* Sidebar Search styling */
.sidebar-search {{
  position: relative;
  margin-bottom: 24px;
}}
.sidebar-search input {{
  width: 100%;
  padding: 10px 14px;
  background-color: var(--infobox-bg);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  color: var(--text-color);
  font-family: var(--font-sans);
  font-size: 0.9rem;
  box-sizing: border-box;
  outline: none;
  transition: var(--transition-base);
}}
.sidebar-search input:focus {{
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(var(--primary-hue), var(--primary-sat), var(--primary-lit), 0.15);
}}
.search-results-dropdown {{
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background-color: var(--infobox-bg);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-hover);
  max-height: 300px;
  overflow-y: auto;
  z-index: 1000;
  display: none;
  margin-top: 6px;
}}
.search-result-item {{
  display: block;
  padding: 10px 14px;
  border-bottom: 1px solid var(--border-color);
  text-decoration: none !important;
  color: var(--text-color) !important;
  transition: var(--transition-base);
}}
.search-result-item:last-child {{
  border-bottom: none;
}}
.search-result-item:hover {{
  background-color: var(--hover-bg);
  color: var(--primary-color) !important;
}}
.search-result-title {{
  font-weight: 600;
  font-size: 0.9rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.search-badge {{
  font-size: 0.7rem;
  padding: 2px 6px;
  background-color: var(--primary-light);
  color: var(--primary-color);
  border-radius: 4px;
  font-weight: 600;
  text-transform: uppercase;
}}
.search-result-summary {{
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-top: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.search-no-results {{
  padding: 14px;
  color: var(--text-muted);
  font-size: 0.9rem;
  text-align: center;
}}

.sidebar-section {{
  margin-bottom: 28px;
}}
.sidebar-section summary {{
  list-style: none;
  outline: none;
  cursor: pointer;
  display: block;
}}
.sidebar-section summary::-webkit-details-marker {{
  display: none;
}}
.sidebar-section summary h3 {{
  display: flex;
  width: 100%;
  justify-content: space-between;
  align-items: center;
  margin-top: 0;
  margin-bottom: 12px;
  border-bottom: 1px solid var(--border-color);
  padding-bottom: 6px;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
  user-select: none;
}}
.sidebar-section summary h3::after {{
  content: '▸';
  font-size: 0.8rem;
  transition: transform 200ms ease;
  color: var(--text-muted);
}}
details.sidebar-section[open] summary h3::after {{
  transform: rotate(90deg);
}}
.sidebar-section ul {{
  list-style: none;
  padding-left: 0;
  margin: 0;
}}
.sidebar-section li {{
  margin: 6px 0;
  font-size: 0.95rem;
}}
.sidebar-section a {{
  color: var(--text-color);
  display: block;
  padding: 6px 10px;
  border-radius: var(--radius-sm);
}}
.sidebar-section a:hover {{
  background-color: var(--hover-bg);
  color: var(--primary-color);
  text-decoration: none;
}}

/* Task list layout and badges */
.task-badge-container {{
  margin-bottom: 24px;
  display: flex;
  gap: 12px;
}}
.badge {{
  display: inline-block;
  padding: 4px 8px;
  font-size: 0.75rem;
  font-weight: 600;
  border-radius: 4px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}}
.badge-todo {{
  background-color: #fef3c7; /* amber 100 */
  color: #b45309; /* amber 700 */
  border: 1px solid #fde68a;
}}
.badge-fixme {{
  background-color: #fee2e2; /* red 100 */
  color: #b91c1c; /* red 700 */
  border: 1px solid #fca5a5;
}}
body.dark .badge-todo {{
  background-color: rgba(217, 119, 6, 0.15);
  color: #fbbf24;
  border-color: rgba(217, 119, 6, 0.3);
}}
body.dark .badge-fixme {{
  background-color: rgba(220, 38, 38, 0.15);
  color: #fca5a5;
  border-color: rgba(220, 38, 38, 0.3);
}}

.task-group {{
  margin-bottom: 16px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}}
.task-group summary {{
  list-style: none;
  background-color: var(--bg-sidebar);
  padding: 12px 16px;
  cursor: pointer;
  font-weight: 600;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--border-color);
  font-size: 0.95rem;
  user-select: none;
}}
.task-group summary::-webkit-details-marker {{
  display: none;
}}
.task-group summary::after {{
  content: '▸';
  transition: transform 200ms ease;
  color: var(--text-muted);
}}
.task-group[open] summary::after {{
  transform: rotate(90deg);
}}
.task-group[open] summary {{
  border-bottom: 1px solid var(--border-strong);
}}
.task-list {{
  list-style: none;
  padding: 0;
  margin: 0;
  background-color: var(--infobox-bg);
}}
.task-item {{
  padding: 12px 16px;
  border-top: 1px solid var(--border-color);
  display: flex;
  align-items: flex-start;
  gap: 12px;
}}
.task-item:first-child {{
  border-top: none;
}}
.task-item:hover {{
  background-color: var(--hover-bg);
}}
.task-line {{
  font-family: var(--font-mono);
  font-size: 0.85rem;
  color: var(--text-muted);
  min-width: 50px;
}}
.task-text {{
  flex: 1;
  font-size: 0.95rem;
  line-height: 1.5;
}}


/* Main content page area */
.main-content {{
  margin-left: 300px;
  flex: 1;
  padding: 60px 80px;
  box-sizing: border-box;
  max-width: 1120px;
  position: relative;
}}

h1, h2, h3, h4, h5, h6 {{
  color: var(--text-color);
  font-family: 'Outfit', sans-serif;
  font-weight: 600;
}}

h1.firstHeading {{
  font-size: 2.5rem;
  margin-top: 0;
  margin-bottom: 20px;
  border-bottom: 3px solid var(--primary-color);
  padding-bottom: 12px;
}}

h2 {{
  font-size: 1.65rem;
  margin-top: 40px;
  margin-bottom: 16px;
  border-bottom: 1px solid var(--border-strong);
  padding-bottom: 8px;
}}

h3 {{
  font-size: 1.25rem;
  margin-top: 32px;
  margin-bottom: 12px;
}}

p, li {{
  line-height: 1.75;
  text-wrap: pretty;
  font-size: 1.05rem;
}}

code {{
  font-family: var(--font-mono);
  background-color: var(--code-bg);
  padding: 3px 6px;
  border-radius: 6px;
  font-size: 0.9em;
  border: 1px solid var(--border-color);
}}

pre {{
  background-color: var(--code-bg);
  border: 1px solid var(--border-strong);
  padding: 20px;
  border-radius: var(--radius-md);
  overflow-x: auto;
  box-shadow: var(--shadow-card);
}}
pre code {{
  padding: 0;
  background-color: transparent;
  border: none;
}}

blockquote {{
  border-left: 4px solid var(--primary-color);
  padding: 4px 20px;
  margin: 24px 0;
  color: var(--text-muted);
  background-color: var(--bg-sidebar);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
}}

/* Infobox styling card */
.infobox {{
  float: right;
  width: 330px;
  background-color: var(--infobox-bg);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-md);
  padding: 18px;
  margin-left: 32px;
  margin-bottom: 28px;
  font-size: 0.9rem;
  box-shadow: var(--shadow-card);
  transition: var(--transition-base);
}}
.infobox:hover {{
  box-shadow: var(--shadow-hover);
}}
.infobox-title {{
  font-size: 1.2rem;
  font-weight: 700;
  font-family: 'Outfit', sans-serif;
  text-align: center;
  margin-bottom: 16px;
  border-bottom: 2.5px solid var(--primary-color);
  padding-bottom: 8px;
}}
.infobox table {{
  width: 100%;
  border-collapse: collapse;
}}
.infobox th {{
  text-align: left;
  padding: 8px 6px;
  width: 40%;
  font-weight: 600;
  color: var(--text-muted);
  border-bottom: 1px solid var(--border-color);
}}
.infobox td {{
  padding: 8px 6px;
  border-bottom: 1px solid var(--border-color);
}}
.infobox tr:last-child th, .infobox tr:last-child td {{
  border-bottom: none;
}}

/* Table of Contents */
.toc {{
  background-color: var(--toc-bg);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-md);
  padding: 20px;
  margin-bottom: 32px;
  display: inline-block;
  min-width: 260px;
  box-shadow: var(--shadow-card);
}}
.toc-title {{
  font-weight: 600;
  font-family: 'Outfit', sans-serif;
  margin-bottom: 12px;
  text-align: center;
  border-bottom: 1px solid var(--border-color);
  padding-bottom: 6px;
}}
.toc ul {{
  list-style: none;
  padding-left: 0;
  margin: 0;
}}
.toc li {{
  margin: 8px 0;
}}

/* Wikitable formatting */
.wikitable {{
  width: 100%;
  border-collapse: collapse;
  margin: 28px 0;
  box-shadow: var(--shadow-card);
  border-radius: var(--radius-md);
  overflow: hidden;
}}
.wikitable th, .wikitable td {{
  border: 1px solid var(--border-color);
  padding: 12px 16px;
  text-align: left;
}}
.wikitable th {{
  background-color: var(--bg-sidebar);
  font-weight: 600;
}}
.wikitable tr:nth-child(even) {{
  background-color: var(--primary-light);
}}

/* Alerts callouts */
.alert {{
  border-left: 4px solid var(--border-strong);
  padding: 16px 20px;
  margin: 24px 0;
  background-color: var(--infobox-bg);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  box-shadow: var(--shadow-card);
}}
.alert-warning {{
  border-left-color: var(--primary-color);
  background-color: rgba({hue}, {sat_raw}%, {lit_raw}%, 0.05);
}}
.alert-note {{
  border-left-color: #3b82f6;
  background-color: rgba(59, 130, 246, 0.05);
}}
.alert-tip {{
  border-left-color: #10b981;
  background-color: rgba(16, 185, 129, 0.05);
}}

/* Inline image assets */
.wiki-image {{
  max-width: 100%;
  height: auto;
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
  margin: 24px 0;
  border: 1px solid var(--border-color);
  display: block;
}}

/* Hero cover illustration */
.wiki-hero {{
  width: 100%;
  margin-bottom: 40px;
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-card);
  background: linear-gradient(135deg, var(--primary-light) 0%, var(--bg-sidebar) 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 40px 0;
  border: 1px solid var(--border-color);
}}
.wiki-hero-title {{
  font-family: 'Outfit', sans-serif;
  font-size: 2.2rem;
  font-weight: 700;
  color: var(--primary-color);
  text-shadow: 0 2px 4px rgba(0,0,0,0.02);
}}

/* Theme Toggle Button */
.theme-toggle {{
  cursor: pointer;
  background: var(--bg-sidebar);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  padding: 10px 18px;
  color: var(--text-color);
  font-size: 0.9rem;
  position: absolute;
  top: 24px;
  right: 60px;
  display: flex;
  align-items: center;
  gap: 8px;
  box-shadow: var(--shadow-card);
  transition: var(--transition-base);
}}
.theme-toggle:hover {{
  background-color: var(--hover-bg);
  box-shadow: var(--shadow-hover);
}}

/* Mermaid graph diagrams overrides */
.mermaid {{
  background-color: var(--card-bg) !important;
  padding: 20px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
  margin: 24px 0;
  display: flex;
  justify-content: center;
}}

/* Responsive layout overrides */
@media (max-width: 992px) {{
  body {{
    flex-direction: column;
  }}
  .sidebar {{
    width: 100%;
    position: relative;
    height: auto;
    border-right: none;
    border-bottom: 1px solid var(--border-strong);
    padding: 24px;
  }}
  .main-content {{
    margin-left: 0;
    padding: 32px 24px;
  }}
  .theme-toggle {{
    position: relative;
    top: 0;
    right: 0;
    margin-top: 16px;
    align-self: flex-start;
  }}
  .infobox {{
    float: none;
    width: 100%;
    margin-left: 0;
  }}
}}
"""

WIKI_JS_CONTENT = """// Theme toggler and Client-Side Search scripts
function toggleTheme() {
  const isDark = document.body.classList.toggle('dark');
  document.documentElement.classList.toggle('dark', isDark);
  localStorage.setItem('theme', isDark ? 'dark' : 'light');
  
  if (window.mermaid) {
    mermaid.initialize({ startOnLoad: false, theme: isDark ? 'dark' : 'neutral' });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  const searchInput = document.getElementById('search-input');
  const searchResults = document.getElementById('search-results');
  
  if (searchInput && searchResults) {
    searchInput.addEventListener('input', (e) => {
      const query = e.target.value.toLowerCase().trim();
      searchResults.innerHTML = '';
      
      if (!query) {
        searchResults.style.display = 'none';
        return;
      }
      
      const index = window.WIKI_SEARCH_INDEX || [];
      const matches = index.filter(item => 
        item.title.toLowerCase().includes(query) || 
        item.category.toLowerCase().includes(query) || 
        (item.summary && item.summary.toLowerCase().includes(query))
      ).slice(0, 10);
      
      if (matches.length === 0) {
        searchResults.innerHTML = '<div class="search-no-results">No matches found</div>';
        searchResults.style.display = 'block';
        return;
      }
      
      matches.forEach(match => {
        const item = document.createElement('a');
        item.href = match.url;
        item.className = 'search-result-item';
        
        const catBadge = `<span class="search-badge">${match.category}</span>`;
        item.innerHTML = `
          <div class="search-result-title">${match.title} ${catBadge}</div>
          ${match.summary ? `<div class="search-result-summary">${match.summary}</div>` : ''}
        `;
        searchResults.appendChild(item);
      });
      
      searchResults.style.display = 'block';
    });
    
    // Close dropdown on click outside
    document.addEventListener('click', (e) => {
      if (!searchInput.contains(e.target) && !searchResults.contains(e.target)) {
        searchResults.style.display = 'none';
      }
    });

    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
      if (e.key === '/' && document.activeElement !== searchInput) {
        e.preventDefault();
        searchInput.focus();
      }
      if (e.key === 'Escape') {
        searchResults.style.display = 'none';
        searchInput.blur();
      }
    });
  }
});
"""

HTML_LAYOUT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} — {brand} Wiki</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Outfit:wght@400;500;600;700&family=Fira+Code:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{css_path}">
  <script>
    (function() {{
      const theme = localStorage.getItem('theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
      if (theme === 'dark') {{
        document.documentElement.classList.add('dark');
        document.addEventListener('DOMContentLoaded', () => {{
          document.body.classList.add('dark');
        }});
      }}
    }})();
  </script>
</head>
<body>
  <div class="sidebar">
    <div class="sidebar-brand"><a href="{index_path}">{brand} Wiki</a></div>
    
    <div class="sidebar-search">
      <input type="text" id="search-input" placeholder="Press '/' to search..." autocomplete="off">
      <div id="search-results" class="search-results-dropdown"></div>
    </div>
    
    <div class="sidebar-section">
      <h3>Navigation</h3>
      <ul>
        <li><a href="{index_path}">Index (Today)</a></li>
        <li><a href="{hot_path}">Hot Cache</a></li>
        <li><a href="{log_path}">Operation Log</a></li>
      </ul>
    </div>
    
    <details class="sidebar-section" open>
      <summary><h3>Categories</h3></summary>
      <ul>
        <li><a href="{wiki_rel_path}concepts/index.html">Concepts</a></li>
        <li><a href="{wiki_rel_path}entities/index.html">Entities</a></li>
        <li><a href="{wiki_rel_path}sources/index.html">Sources</a></li>
        <li><a href="{wiki_rel_path}notes/index.html">Notes</a></li>
        <li><a href="{wiki_rel_path}reports/index.html">Reports</a></li>
      </ul>
    </details>
  </div>
  
  <div class="main-content">
    <button class="theme-toggle" onclick="toggleTheme()">
      <span class="theme-icon">🌓</span> Toggle Theme
    </button>
    <h1 class="firstHeading">{title}</h1>
    <div class="wiki-body">
      {body}
    </div>
  </div>
  
  <script src="{search_index_path}"></script>
  <script src="{wiki_js_path}"></script>
  <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
  <script>
    document.addEventListener('DOMContentLoaded', () => {{
      const isDark = document.body.classList.contains('dark');
      mermaid.initialize({{ startOnLoad: true, theme: isDark ? 'dark' : 'neutral' }});
    }});
  </script>
</body>
</html>
"""

CLAUDE_MD_TEMPLATE = """# {brand} HTML Wiki Schema

> A personal LLM-managed HTML wiki.
> The LLM owns writing to `wiki-html/wiki/`. The user owns `wiki-html/raw/`.

## Purpose

{brand} documentation, architecture guidelines, and codebase wiki.

## The Three Layers

1. **`raw/`** — immutable markdown, codebase metadata scans, or text sources.
2. **`wiki-html/wiki/`** — beautiful, responsive Wikipedia-style HTML pages.
3. **`CLAUDE.md`** (this file) — schema of the wiki conventions.

## Categorical Directories

- `sources/` — summaries of ingested documents or codebase scans.
- `entities/` — packages, services, libraries, databases.
- `concepts/` — architecture, designs, APIs, protocols.
- `notes/` — loose pages, quick notes, query answers.
- `reports/` — automated system outputs like codebase reports or lint checks.

## Bookkeeping Invariants

1. **Write directly in HTML**: All pages use clean semantic HTML.
2. **Relative Linking**: Internal links point relative to `.html` destinations.
3. **Search Index**: Keep `search-index.js` updated on all index writes.
4. **Log operations**: Append entry to `wiki-html/wiki/log.html` on every write.
5. **Update Index**: Maintain categorized lists in `wiki-html/wiki/index.html`.
"""

README_MD_TEMPLATE = """# {brand} HTML Wiki

Welcome to your LLM-managed Wikipedia-style HTML Wiki!

## Structure

- `/raw` — Raw documentation sources and codebase audits.
- `/wiki` — Generated HTML pages, stylesheets, search index, and assets.
  - `/wiki/index.html` — The main portal and catalog.
  - `/wiki/log.html` — Log of all ingest and search operations.
  - `/wiki/hot.html` — Hot cache summarizing current activities.

## Scripts

Use these tools in `.agents/skills/html-wiki-manager/scripts/` to maintain the wiki:
- `sync_codebase_wiki.py` — Analyze codebase and seed the raw scans.
- `lint_html_wiki.py` — Verify link targets and check structure.
- `append_html_log.py` — Log new actions.
- `update_html_index.py` — Update index categories.
"""

def scaffold_wiki(root: Path, name: str, theme: str) -> None:
    html_root = root / "wiki-html"
    wiki_dir = html_root / "wiki"
    
    # Create directories
    for sub in ["sources", "entities", "concepts", "notes", "reports", "assets"]:
        (wiki_dir / sub).mkdir(parents=True, exist_ok=True)
    (html_root / "raw").mkdir(parents=True, exist_ok=True)

    # Resolve theme HSL values
    theme_info = THEME_HUES.get(theme.lower(), THEME_HUES["amber"])
    hue, sat, lit = theme_info
    sat_raw = int(sat.replace('%', ''))
    lit_raw = int(lit.replace('%', ''))

    # Write stylesheet
    css_content = DEFAULT_CSS_TEMPLATE.format(
        hue=hue, sat=sat, lit=lit, sat_raw=sat_raw, lit_raw=lit_raw
    )
    (wiki_dir / "style.css").write_text(css_content.strip(), encoding="utf-8")

    # Write wiki.js javascript helpers
    (wiki_dir / "wiki.js").write_text(WIKI_JS_CONTENT.strip(), encoding="utf-8")

    # Write empty search-index.js
    (wiki_dir / "search-index.js").write_text("window.WIKI_SEARCH_INDEX = [];", encoding="utf-8")

    # Write base pages
    index_body = """
    <div class="wiki-hero">
      <div class="wiki-hero-title">{brand} Wiki Portal</div>
    </div>
    <h2>Welcome</h2>
    <p>Welcome to the {brand} knowledge base. This wiki documents the architecture, dependencies, and modules of the project.</p>
    
    <h2 id="concepts">Concepts</h2>
    <ul>
      <li><em>No concepts ingested yet. Run <code>sync_codebase_wiki.py</code> or write concept pages.</em></li>
    </ul>
    
    <h2 id="entities">Entities</h2>
    <ul>
      <li><em>No entities defined yet.</em></li>
    </ul>
    
    <h2 id="sources">Sources</h2>
    <ul>
      <li><em>No sources summarized yet.</em></li>
    </ul>
    
    <h2 id="notes">Notes</h2>
    <ul>
      <li><em>No notes filed yet.</em></li>
    </ul>
    
    <h2 id="reports">Reports</h2>
    <ul>
      <li><em>No reports generated yet.</em></li>
    </ul>
    """.format(brand=name)

    index_html = HTML_LAYOUT.format(
        title="Main Page",
        brand=name,
        index_path="index.html",
        hot_path="hot.html",
        log_path="log.html",
        wiki_rel_path="",
        css_path="style.css",
        search_index_path="search-index.js",
        wiki_js_path="wiki.js",
        body=index_body
    )
    (wiki_dir / "index.html").write_text(index_html, encoding="utf-8")

    log_body = """
    <h2>Operational Activity Log</h2>
    <div class="wiki-body">
      <!-- Logs will be inserted here -->
    </div>
    """
    log_html = HTML_LAYOUT.format(
        title="Operation Log",
        brand=name,
        index_path="index.html",
        hot_path="hot.html",
        log_path="log.html",
        wiki_rel_path="",
        css_path="style.css",
        search_index_path="search-index.js",
        wiki_js_path="wiki.js",
        body=log_body
    )
    (wiki_dir / "log.html").write_text(log_html, encoding="utf-8")

    hot_body = """
    <h2>Hot Cache</h2>
    <p>Active development focus, tasks, and recent ingests.</p>
    <h3>Vault State</h3>
    <table class="wikitable">
      <tr><th>Statistic</th><th>Value</th></tr>
      <tr><td>Recent Sync</td><td>Initial scaffolding</td></tr>
      <tr><td>Total Pages</td><td>3 (Index, Log, Hot)</td></tr>
    </table>
    """
    hot_html = HTML_LAYOUT.format(
        title="Hot Cache",
        brand=name,
        index_path="index.html",
        hot_path="hot.html",
        log_path="log.html",
        wiki_rel_path="",
        css_path="style.css",
        search_index_path="search-index.js",
        wiki_js_path="wiki.js",
        body=hot_body
    )
    (wiki_dir / "hot.html").write_text(hot_html, encoding="utf-8")

    # Write Schema & Readme
    (html_root / "CLAUDE.md").write_text(CLAUDE_MD_TEMPLATE.format(brand=name), encoding="utf-8")
    (html_root / "README.md").write_text(README_MD_TEMPLATE.format(brand=name), encoding="utf-8")

    print(f"Scaffolded HTML Wiki at {html_root} with theme '{theme}' and brand '{name}'.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a new codebase-aware HTML wiki.",
    )
    parser.add_argument(
        "--path", default=".",
        help="Wiki root directory (default: current directory).",
    )
    parser.add_argument(
        "--brand", default="Project",
        help="Brand name for the wiki header and title.",
    )
    parser.add_argument(
        "--theme", default="amber",
        choices=list(THEME_HUES.keys()),
        help="Theme colors (amber, emerald, indigo, rose, violet, slate).",
    )
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    scaffold_wiki(root, args.brand, args.theme)
    return 0


if __name__ == "__main__":
    sys.exit(main())
