#!/usr/bin/env python3
"""
generate_html_wiki.py — Compile a Markdown wiki directory to a Wikipedia-style HTML wiki.
"""

import argparse
import os
import re
import sys
from pathlib import Path

# Base HTML page template
HTML_TEMPLATE = """<!DOCTYPE html>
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
  {sidebar}
  <div class="main-content">
    <button class="theme-toggle" onclick="toggleTheme()">
      <span class="theme-icon">🌓</span> Toggle Theme
    </button>
    <h1 class="firstHeading">{title}</h1>
    {infobox}
    {toc}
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


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    frontmatter = {}
    content = text
    
    # Match frontmatter block
    if text.startswith('---\n') or text.startswith('---\r\n'):
        parts = re.split(r'^---\r?\n', text, maxsplit=2, flags=re.MULTILINE)
        if len(parts) >= 3:
            fm_text = parts[1]
            content = parts[2]
            
            for line in fm_text.splitlines():
                if ':' in line:
                    k, v = line.split(':', 1)
                    frontmatter[k.strip()] = v.strip().strip('"').strip("'")
    return frontmatter, content


def get_relative_link(current_path: str, target_path: str) -> str:
    return os.path.relpath(target_path, Path(current_path).parent).replace(os.path.sep, '/')


def inline_markdown_to_html(text: str) -> str:
    # Images: ![alt_text](image_url)
    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img src="\2" alt="\1" class="wiki-image">', text)
    # Bold: **text**
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    # Italic: *text*
    text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
    # Links: [text](link)
    def link_repl(match):
        link_text = match.group(1)
        link_target = match.group(2)
        # Convert link target .md to .html
        if link_target.endswith('.md'):
            link_target = link_target[:-3] + '.html'
        elif '.md#' in link_target:
            link_target = link_target.replace('.md#', '.html#')
        return f'<a href="{link_target}">{link_text}</a>'
    
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link_repl, text)
    return text


def render_table(rows: list[str]) -> str:
    parsed_rows = []
    for r in rows:
        cells = [c.strip() for c in r.split('|')[1:-1]]
        parsed_rows.append(cells)
        
    if len(parsed_rows) < 1:
        return ""
        
    html = ['<table class="wikitable">']
    has_separator = False
    first_data_row = 1
    if len(parsed_rows) > 1:
        if all(re.match(r'^:?-+:?$', cell) for cell in parsed_rows[1]):
            has_separator = True
            first_data_row = 2
            
    # Header
    html.append('<thead><tr>')
    for cell in parsed_rows[0]:
        html.append(f'<th>{inline_markdown_to_html(cell)}</th>')
    html.append('</tr></thead>')
    
    # Body
    html.append('<tbody>')
    for row in parsed_rows[first_data_row:]:
        html.append('<tr>')
        for cell in row:
            html.append(f'<td>{inline_markdown_to_html(cell)}</td>')
        html.append('</tr>')
    html.append('</tbody>')
    html.append('</table>')
    return '\n'.join(html)


def markdown_to_html(md_text: str) -> str:
    md_text = md_text.replace('\r\n', '\n')
    
    # 1. Pull out code blocks
    code_blocks = []
    def save_code_block(match):
        lang = match.group(1) or ""
        code = match.group(2)
        placeholder = f"<!--CODEBLOCK_{len(code_blocks)}-->"
        code_blocks.append((lang, code))
        return placeholder
    
    md_text = re.sub(r'```(\w*)\n(.*?)```', save_code_block, md_text, flags=re.DOTALL)
    
    # 2. Pull out inline code
    inline_codes = []
    def save_inline_code(match):
        code = match.group(1)
        placeholder = f"<!--INLINECODE_{len(inline_codes)}-->"
        inline_codes.append(code)
        return placeholder
    md_text = re.sub(r'`([^`\n]+)`', save_inline_code, md_text)
    
    # 3. Pre-process tables
    lines = md_text.split('\n')
    in_table = False
    table_rows = []
    new_lines = []
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('|') and stripped.endswith('|'):
            in_table = True
            table_rows.append(stripped)
        else:
            if in_table:
                new_lines.append(render_table(table_rows))
                table_rows = []
                in_table = False
            new_lines.append(line)
    if in_table:
        new_lines.append(render_table(table_rows))
    md_text = '\n'.join(new_lines)

    # 4. Block-level parsing
    lines = md_text.split('\n')
    processed_blocks = []
    
    in_list = False
    list_items = []
    
    in_quote = False
    quote_type = None
    alert_kind = None
    quote_lines = []
    
    for line in lines:
        stripped = line.strip()
        
        # Blockquotes/Alerts
        if line.startswith('>'):
            in_quote = True
            quote_line = line[1:].strip()
            if not quote_lines and re.match(r'^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]$', quote_line, re.IGNORECASE):
                alert_kind = re.match(r'^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]$', quote_line, re.IGNORECASE).group(1).lower()
                quote_type = 'alert'
            else:
                quote_lines.append(quote_line)
            continue
        elif in_quote:
            if quote_type == 'alert':
                processed_blocks.append(f'<div class="alert alert-{alert_kind}">' + '\n'.join([f'<p>{inline_markdown_to_html(l)}</p>' for l in quote_lines if l.strip()]) + '</div>')
            else:
                processed_blocks.append('<blockquote>' + '\n'.join([f'<p>{inline_markdown_to_html(l)}</p>' for l in quote_lines if l.strip()]) + '</blockquote>')
            in_quote = False
            quote_type = None
            alert_kind = None
            quote_lines = []
            
        # Lists
        list_match = re.match(r'^(\s*)([-\*])\s+(.*)$', line)
        if list_match:
            content = list_match.group(3)
            if not in_list:
                in_list = True
                processed_blocks.append('<ul>')
            processed_blocks.append(f'<li>{inline_markdown_to_html(content)}</li>')
            continue
        elif in_list and stripped == "":
            processed_blocks.append('</ul>')
            in_list = False
        elif in_list and not list_match:
            processed_blocks.append('</ul>')
            in_list = False
            
        # Headings
        heading_match = re.match(r'^(#{1,6})\s+(.*)$', line)
        if heading_match:
            level = len(heading_match.group(1))
            heading_content = inline_markdown_to_html(heading_match.group(2))
            heading_slug = re.sub(r'[^a-z0-9\-]+', '-', heading_content.lower()).strip('-')
            
            if level == 1:
                processed_blocks.append(f'<h2 id="{heading_slug}">{heading_content}</h2>')
            else:
                processed_blocks.append(f'<h{level} id="{heading_slug}">{heading_content}</h{level}>')
            continue
            
        # Horizontal rules
        if re.match(r'^(\s*[-*_]){3,}\s*$', line):
            processed_blocks.append('<hr/>')
            continue
            
        # Pre-rendered code/tables
        if line.startswith('<!--CODEBLOCK_') or line.startswith('<!--INLINECODE_') or line.startswith('<table'):
            processed_blocks.append(line)
            continue
            
        # Paragraphs
        if stripped != "":
            processed_blocks.append(f'<p>{inline_markdown_to_html(line)}</p>')
            
    # Clean leftovers
    if in_quote:
        if quote_type == 'alert':
            processed_blocks.append(f'<div class="alert alert-{alert_kind}">' + '\n'.join([f'<p>{inline_markdown_to_html(l)}</p>' for l in quote_lines if l.strip()]) + '</div>')
        else:
            processed_blocks.append('<blockquote>' + '\n'.join([f'<p>{inline_markdown_to_html(l)}</p>' for l in quote_lines if l.strip()]) + '</blockquote>')
    if in_list:
        processed_blocks.append('</ul>')
        
    html_out = '\n'.join(processed_blocks)

    # Re-inject inline code placeholders
    for i, code in enumerate(inline_codes):
        html_out = html_out.replace(f"<!--INLINECODE_{i}-->", f"<code>{code}</code>")
        
    # Re-inject code block placeholders
    for i, (lang, code) in enumerate(code_blocks):
        if lang == 'mermaid':
            html_code = f'<pre class="mermaid">{code.strip()}</pre>'
        else:
            escaped_code = code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            class_str = f' class="language-{lang}"' if lang else ""
            html_code = f'<pre><code{class_str}>{escaped_code}</code></pre>'
        html_out = html_out.replace(f"<!--CODEBLOCK_{i}-->", html_code)
        
    return html_out


def build_infobox(frontmatter: dict[str, str], title: str, current_path: str) -> str:
    if not frontmatter:
        return ""
    
    html = ['<div class="infobox">']
    html.append(f'<div class="infobox-title">{title}</div>')
    html.append('<table>')
    
    labels = {
        'kind': 'Kind',
        'type': 'Type',
        'date': 'Date',
        'ingested': 'Ingested',
        'updated': 'Updated',
        'status': 'Status',
        'raw': 'Raw Source',
        'sources': 'Sources',
        'tags': 'Tags'
    }
    
    for key, value in frontmatter.items():
        label = labels.get(key, key.capitalize())
        if key == 'raw':
            link_target = value
            if link_target.endswith('.md'):
                link_target = link_target[:-3] + '.html'
            # Adjust raw source link from current page if it's relative to root
            if not link_target.startswith('.'):
                link_target = get_relative_link(current_path, link_target)
            value = f'<a href="{link_target}">{Path(value).name}</a>'
        html.append(f'<tr><th>{label}</th><td>{value}</td></tr>')
        
    html.append('</table></div>')
    return '\n'.join(html)


def build_toc(md_text: str) -> str:
    headings = []
    for line in md_text.splitlines():
        heading_match = re.match(r'^(#{2,3})\s+(.*)$', line)
        if heading_match:
            level = len(heading_match.group(1))
            heading_content = inline_markdown_to_html(heading_match.group(2))
            heading_slug = re.sub(r'[^a-z0-9\-]+', '-', heading_content.lower()).strip('-')
            headings.append((level, heading_content, heading_slug))
            
    if len(headings) < 3:
        return ""
        
    html = ['<div class="toc">', '<div class="toc-title">Contents</div>', '<ul>']
    for level, content, slug in headings:
        indent_class = ' style="padding-left: 20px;"' if level == 3 else ""
        html.append(f'<li{indent_class}><a href="#{slug}">{content}</a></li>')
    html.append('</ul>')
    html.append('</div>')
    return '\n'.join(html)


def scan_wiki_pages(root: Path) -> dict[str, list[tuple[str, str]]]:
    pages = {
        'root': [],
        'sources': [],
        'entities': [],
        'concepts': [],
        'notes': [],
        'reports': [],
        'raw': []
    }
    
    wiki_path = root / "wiki"
    
    # 1. Scan wiki/wiki/ folders
    for path in (wiki_path / "wiki").rglob('*.md'):
        if '.system_generated' in path.parts:
            continue
        rel_path = path.relative_to(wiki_path / "wiki")
        parts = rel_path.parts
        
        category = 'root'
        if len(parts) > 1:
            category = parts[0]
            
        title = path.stem.replace('-', ' ').replace('_', ' ').capitalize()
        try:
            content = path.read_text(encoding='utf-8')
            match = re.search(r'^#\s+(.*)$', content, re.MULTILINE)
            if match:
                title = match.group(1).strip()
        except Exception:
            pass
            
        # Target HTML relative path from wiki-html/ root
        html_rel_path = ("wiki" / rel_path.with_suffix('.html')).as_posix()
        
        if category in pages:
            pages[category].append((title, html_rel_path))
            
    # 2. Scan wiki/raw/
    for path in (wiki_path / "raw").rglob('*.md'):
        rel_path = path.relative_to(wiki_path / "raw")
        title = path.stem.replace('-', ' ').replace('_', ' ').capitalize()
        html_rel_path = ("raw" / rel_path.with_suffix('.html')).as_posix()
        pages['raw'].append((title, html_rel_path))
        
    for cat in pages:
        pages[cat] = sorted(pages[cat], key=lambda x: x[0].lower())
        
    return pages


def build_sidebar(pages: dict[str, list[tuple[str, str]]], current_path: str, brand: str) -> str:
    html = ['<div class="sidebar">']
    
    index_link = get_relative_link(current_path, "wiki/index.html")
    html.append(f'<div class="sidebar-brand"><a href="{index_link}">{brand} Wiki</a></div>')
    
    # Client-side search bar
    html.append('<div class="sidebar-search">')
    html.append('  <input type="text" id="search-input" placeholder="Press \'/\' to search..." autocomplete="off">')
    html.append('  <div id="search-results" class="search-results-dropdown"></div>')
    html.append('</div>')
    
    # Navigation
    html.append('<div class="sidebar-section">')
    html.append('<h3>Navigation</h3>')
    html.append('<ul>')
    html.append(f'<li><a href="{get_relative_link(current_path, "wiki/index.html")}">Index (Today)</a></li>')
    html.append(f'<li><a href="{get_relative_link(current_path, "wiki/hot.html")}">Hot Cache</a></li>')
    html.append(f'<li><a href="{get_relative_link(current_path, "wiki/log.html")}">Operation Log</a></li>')
    html.append('</ul>')
    html.append('</div>')
    
    def format_section(title, category_key):
        if category_key not in pages or not pages[category_key]:
            return
            
        # Determine if this category contains the currently active page
        is_active = False
        if current_path.endswith(f"{category_key}/index.html"):
            is_active = True
        else:
            for _, item_path in pages[category_key]:
                if current_path == item_path:
                    is_active = True
                    break
                
        open_attr = " open" if is_active else ""
        html.append(f'<details class="sidebar-section"{open_attr}>')
        html.append(f'  <summary><h3>{title}</h3></summary>')
        html.append('  <ul>')
        for item_title, item_path in pages[category_key]:
            if item_path in ["wiki/index.html", "wiki/log.html", "wiki/hot.html"]:
                continue
            link = get_relative_link(current_path, item_path)
            active_class = ' style="font-weight: bold; text-decoration: underline;"' if current_path == item_path else ""
            html.append(f'    <li><a href="{link}"{active_class}>{item_title}</a></li>')
        html.append('  </ul>')
        html.append('</details>')
        
    format_section("Concepts", "concepts")
    format_section("Entities", "entities")
    format_section("Sources", "sources")
    format_section("Notes", "notes")
    format_section("Reports", "reports")
    format_section("Raw Documents", "raw")
    
    html.append('</div>')
    return '\n'.join(html)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile a Markdown wiki directory to a Wikipedia-style HTML wiki.",
    )
    parser.add_argument(
        "--path", default=".",
        help="Wiki root directory (default: current directory).",
    )
    parser.add_argument(
        "--brand", default=None,
        help="Brand name for the wiki (auto-discovered if omitted).",
    )
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    wiki_path = root / "wiki"
    html_root = root / "wiki-html"

    # Brand Auto-Discovery
    brand_name = args.brand
    if not brand_name:
        index_path = html_root / "wiki" / "index.html"
        if index_path.exists():
            try:
                index_content = index_path.read_text(encoding="utf-8")
                brand_match = re.search(r'<title>[^—<]+ — ([^<]+) Wiki</title>', index_content)
                if brand_match:
                    brand_name = brand_match.group(1).strip()
            except Exception:
                pass
        if not brand_name:
            pkg_json = root / "package.json"
            if pkg_json.exists():
                try:
                    import json
                    pkg = json.loads(pkg_json.read_text(encoding="utf-8", errors="ignore"))
                    raw_name = pkg.get("name", "")
                    if raw_name:
                        brand_name = raw_name.replace("-", " ").replace("_", " ").capitalize()
                except Exception:
                    pass
        if not brand_name:
            brand_name = "Project"

    # Step 1: Scan all pages for navigation links
    try:
        pages = scan_wiki_pages(root)
    except Exception as e:
        print(f"error scanning pages: {e}", file=sys.stderr)
        return 1
        
    # Step 2: Convert each page
    # Compile wiki/wiki/ pages
    for path in (wiki_path / "wiki").rglob('*.md'):
        if '.system_generated' in path.parts:
            continue
        rel_path = path.relative_to(wiki_path / "wiki")
        current_rel_path = ("wiki" / rel_path.with_suffix('.html')).as_posix()
        
        # Read content
        text = path.read_text(encoding='utf-8')
        frontmatter, content = parse_frontmatter(text)
        
        # Determine title
        title = path.stem.replace('-', ' ').replace('_', ' ').capitalize()
        # Look for first heading
        heading_match = re.search(r'^#\s+(.*)$', content, re.MULTILINE)
        if heading_match:
            title = heading_match.group(1).strip()
            # Remove the first heading from rendering to avoid duplicate title
            content = re.sub(r'^#\s+.*$', '', content, count=1, flags=re.MULTILINE)
            
        body = markdown_to_html(content)
        sidebar = build_sidebar(pages, current_rel_path, brand_name)
        infobox = build_infobox(frontmatter, title, current_rel_path)
        toc = build_toc(content)
        css_path = get_relative_link(current_rel_path, "wiki/style.css")
        search_index_path = get_relative_link(current_rel_path, "wiki/search-index.js")
        wiki_js_path = get_relative_link(current_rel_path, "wiki/wiki.js")
        
        html = HTML_TEMPLATE.format(
            title=title,
            brand=brand_name,
            sidebar=sidebar,
            infobox=infobox,
            toc=toc,
            body=body,
            css_path=css_path,
            search_index_path=search_index_path,
            wiki_js_path=wiki_js_path
        )
        
        out_path = html_root / "wiki" / rel_path.with_suffix('.html')
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding='utf-8')
        print(f"Compiled: wiki/wiki/{rel_path} -> wiki-html/wiki/{rel_path.with_suffix('.html')}")
        
    # Compile wiki/raw/ pages
    for path in (wiki_path / "raw").rglob('*.md'):
        rel_path = path.relative_to(wiki_path / "raw")
        current_rel_path = ("raw" / rel_path.with_suffix('.html')).as_posix()
        
        text = path.read_text(encoding='utf-8')
        frontmatter, content = parse_frontmatter(text)
        
        title = path.stem.replace('-', ' ').replace('_', ' ').capitalize()
        heading_match = re.search(r'^#\s+(.*)$', content, re.MULTILINE)
        if heading_match:
            title = heading_match.group(1).strip()
            content = re.sub(r'^#\s+.*$', '', content, count=1, flags=re.MULTILINE)
            
        body = markdown_to_html(content)
        sidebar = build_sidebar(pages, current_rel_path, brand_name)
        infobox = build_infobox(frontmatter, title, current_rel_path)
        toc = build_toc(content)
        css_path = get_relative_link(current_rel_path, "wiki/style.css")
        search_index_path = get_relative_link(current_rel_path, "wiki/search-index.js")
        wiki_js_path = get_relative_link(current_rel_path, "wiki/wiki.js")
        
        html = HTML_TEMPLATE.format(
            title=title,
            brand=brand_name,
            sidebar=sidebar,
            infobox=infobox,
            toc=toc,
            body=body,
            css_path=css_path,
            search_index_path=search_index_path,
            wiki_js_path=wiki_js_path
        )
        
        out_path = html_root / "raw" / rel_path.with_suffix('.html')
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding='utf-8')
        print(f"Compiled: wiki/raw/{rel_path} -> wiki-html/raw/{rel_path.with_suffix('.html')}")

    # Step 3: Compile category directory landing index.html files
    categories_to_index = {
        "concepts": "Concepts Index",
        "entities": "Entities Index",
        "sources": "Sources Index",
        "notes": "Notes Index",
        "reports": "Reports Index",
        "raw": "Raw Documents Index"
    }
    
    for category_key, category_title in categories_to_index.items():
        if category_key == "raw":
            current_rel_path = "raw/index.html"
            out_path = html_root / "raw" / "index.html"
        else:
            current_rel_path = f"wiki/{category_key}/index.html"
            out_path = html_root / "wiki" / category_key / "index.html"
            
        items_html = []
        items_html.append(f"<h2>{category_title}</h2>")
        items_html.append(f"<p>Listing all files cataloged in the <strong>{category_title}</strong> category.</p>")
        
        if category_key in pages and pages[category_key]:
            items_html.append('<ul class="wiki-list" style="line-height: 2.0; font-size: 1.1rem; padding-left: 20px;">')
            for item_title, item_path in pages[category_key]:
                link = get_relative_link(current_rel_path, item_path)
                items_html.append(f'  <li><a href="{link}">{item_title}</a></li>')
            items_html.append("</ul>")
        else:
            items_html.append("<p><em>No entries found in this category.</em></p>")
            
        body_content = "\n".join(items_html)
        sidebar = build_sidebar(pages, current_rel_path, brand_name)
        css_path = get_relative_link(current_rel_path, "wiki/style.css")
        search_index_path = get_relative_link(current_rel_path, "wiki/search-index.js")
        wiki_js_path = get_relative_link(current_rel_path, "wiki/wiki.js")
        
        html = HTML_TEMPLATE.format(
            title=category_title,
            brand=brand_name,
            sidebar=sidebar,
            infobox="",
            toc="",
            body=body_content,
            css_path=css_path,
            search_index_path=search_index_path,
            wiki_js_path=wiki_js_path
        )
        
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding='utf-8')
        print(f"Compiled Category Landing Page: {current_rel_path}")

    print("Success! HTML wiki completely generated in wiki-html/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
