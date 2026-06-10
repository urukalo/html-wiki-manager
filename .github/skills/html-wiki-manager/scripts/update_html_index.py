#!/usr/bin/env python3
"""
update_html_index.py — Add or update an entry in wiki-html/wiki/index.html under a category and rebuild search-index.js.
"""

import argparse
import re
import sys
import json
from pathlib import Path


def rebuild_search_index(root: Path) -> None:
    wiki_dir = root / "wiki-html" / "wiki"
    search_index_path = wiki_dir / "search-index.js"
    
    index_items = []
    
    # Scan categorical directories
    subdirs = ["concepts", "entities", "sources", "notes", "reports"]
    for sub in subdirs:
        dir_path = wiki_dir / sub
        if not dir_path.exists() or not dir_path.is_dir():
            continue
        for html_file in dir_path.rglob("*.html"):
            if html_file.name == "index.html":
                continue
            try:
                # Relative URL path from the wiki/ root
                rel_url = f"{sub}/{html_file.relative_to(dir_path).as_posix()}"
                text = html_file.read_text(encoding="utf-8")
                
                # Extract Title
                title_match = re.search(r'<h1 class="firstHeading">([^<]+)</h1>', text)
                if not title_match:
                    title_match = re.search(r'<title>([^—<]+) —', text)
                title = title_match.group(1).strip() if title_match else html_file.stem.replace("-", " ").capitalize()
                
                # Extract Summary: find first paragraph in wiki-body
                summary = ""
                body_match = re.search(r'<div class="wiki-body">(.*?)</div>', text, re.DOTALL)
                if body_match:
                    body_text = body_match.group(1)
                    # Clean tags inside paragraph
                    p_match = re.search(r'<p>(.*?)</p>', body_text, re.DOTALL)
                    if p_match:
                        raw_p = p_match.group(1)
                        # Strip HTML tags
                        summary = re.sub(r'<[^>]*>', '', raw_p).strip()
                        if len(summary) > 120:
                            summary = summary[:120] + "..."
                        
                if not summary:
                    # fallback to any text in the file
                    p_any = re.search(r'<p>(.*?)</p>', text, re.DOTALL)
                    if p_any:
                        summary = re.sub(r'<[^>]*>', '', p_any.group(1)).strip()
                        if len(summary) > 120:
                            summary = summary[:120] + "..."
                        
                index_items.append({
                    "title": title,
                    "url": rel_url,
                    "category": sub.capitalize(),
                    "summary": summary
                })
            except Exception as e:
                print(f"Warning: failed to index {html_file}: {e}")
                
    # Also add root system files
    system_files = [
        ("index.html", "Main Page", "Concepts, Entities, Sources, and Reports catalog."),
        ("log.html", "Operation Log", "Chronological audit trail of all wiki operations."),
        ("hot.html", "Hot Cache", "Vault statistics, active tasks, and recent focused content.")
    ]
    for filename, title, summary in system_files:
        if (wiki_dir / filename).exists():
            index_items.append({
                "title": title,
                "url": filename,
                "category": "System",
                "summary": summary
            })
            
    index_json = json.dumps(index_items, indent=2)
    js_content = f"window.WIKI_SEARCH_INDEX = {index_json};"
    search_index_path.write_text(js_content, encoding="utf-8")
    print(f"Rebuilt client-side search index with {len(index_items)} entries.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Add or update an entry in wiki-html/wiki/index.html under a category.",
    )
    parser.add_argument(
        "--path", default=".",
        help="Wiki root directory (default: current directory).",
    )
    parser.add_argument(
        "--category", required=True,
        help="Category name (e.g. Sources, Entities, Concepts, Notes, Reports).",
    )
    parser.add_argument(
        "--title", required=True,
        help="Page title.",
    )
    parser.add_argument(
        "--page-path", required=True,
        help="Relative path to the HTML page.",
    )
    parser.add_argument(
        "--summary", default="",
        help="One-line summary details.",
    )
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    category = args.category.strip().capitalize()
    
    # 1. Update the Markdown index source file if it exists
    index_md_path = root / "wiki" / "wiki" / "index.md"
    if index_md_path.exists():
        try:
            md_content = index_md_path.read_text(encoding="utf-8")
            pattern = re.compile(
                r'(##\s+' + re.escape(category) + r'\n(?:[^\n]*\n)*?)(?=\n##|\Z)',
                re.IGNORECASE
            )
            md_match = pattern.search(md_content)
            md_page_path = args.page_path.replace(".html", ".md")
            new_entry = f"- [{args.title}]({md_page_path}) — {args.summary}"
            
            if md_match:
                section_text = md_match.group(1)
                title_esc = re.escape(args.title)
                if re.search(r'\[\s*' + title_esc + r'\s*\]', section_text):
                    lines = section_text.splitlines()
                    for i, line in enumerate(lines):
                        if re.search(r'\[\s*' + title_esc + r'\s*\]', line):
                            lines[i] = new_entry
                            break
                    new_section_text = "\n".join(lines) + "\n"
                else:
                    # Check for placeholder line (e.g. *No entities defined yet.*)
                    placeholder_pattern = re.compile(r'-\s*\*No\s+[^*]+defined[^*]+yet\*', re.IGNORECASE)
                    if placeholder_pattern.search(section_text):
                        new_section_text = placeholder_pattern.sub(new_entry, section_text)
                    else:
                        placeholder_pattern_em = re.compile(r'-\s*\*No\s+[^*]+Ingested[^*]+yet\*', re.IGNORECASE)
                        if placeholder_pattern_em.search(section_text):
                            new_section_text = placeholder_pattern_em.sub(new_entry, section_text)
                        else:
                            new_section_text = section_text.rstrip() + f"\n{new_entry}\n"
                
                new_md_content = md_content[:md_match.start()] + new_section_text + md_content[md_match.end():]
                index_md_path.write_text(new_md_content, encoding="utf-8")
                print(f"Updated index.md under category {category} with {args.title}")
        except Exception as e:
            print(f"Warning: failed to update index.md: {e}")

    # 2. Update HTML index directly (fallback / sync)
    index_path = root / "wiki-html" / "wiki" / "index.html"
    if index_path.exists():
        try:
            text = index_path.read_text(encoding="utf-8")
            category_pattern = re.compile(
                r'(<h2[^>]* id="' + re.escape(category.lower()) + r'"[^>]*>' + re.escape(category) + r'</h2>(?:(?!<h2).)*?<ul>)',
                re.IGNORECASE | re.DOTALL
            )
            
            match = category_pattern.search(text)
            new_html_entry = f'<li><a href="{args.page_path}">{args.title}</a> — {args.summary}</li>'
            
            if match:
                start_idx = match.end()
                end_idx = text.find('</ul>', start_idx)
                if end_idx != -1:
                    ul_content = text[start_idx:end_idx]
                    title_pattern = re.compile(
                        r'<li><a href="[^"]+">' + re.escape(args.title) + r'</a>',
                        re.IGNORECASE
                    )
                    
                    lines = ul_content.splitlines()
                    replaced = False
                    for i, line in enumerate(lines):
                        if title_pattern.search(line):
                            lines[i] = f'      {new_html_entry}'
                            replaced = True
                            break
                    
                    if not replaced:
                        placeholder_pattern = re.compile(r'<li>\s*<em>No\s+[^<]+Ingested[^<]+yet[^<]*</em>\s*</li>', re.IGNORECASE)
                        if placeholder_pattern.search(ul_content):
                            new_ul_content = f'\n      {new_html_entry}\n'
                        else:
                            placeholder_pattern_defined = re.compile(r'<li>\s*<em>No\s+[^<]+defined[^<]+yet[^<]*</em>\s*</li>', re.IGNORECASE)
                            if placeholder_pattern_defined.search(ul_content):
                                new_ul_content = f'\n      {new_html_entry}\n'
                            else:
                                new_ul_content = ul_content.rstrip() + f'\n      {new_html_entry}\n'
                    else:
                        new_ul_content = '\n'.join(lines)
                        
                    new_text = text[:start_idx] + new_ul_content + text[end_idx:]
                    index_path.write_text(new_text, encoding="utf-8")
                    print(f"Updated index.html under category {category} with {args.title}")
        except Exception as e:
            print(f"Warning: failed to update index.html directly: {e}")
            
    # 3. Rebuild search index
    rebuild_search_index(root)
    
    # 4. Rebuild category index pages and sidebars
    try:
        import subprocess
        # Get brand from main index if possible
        brand_name = "Project"
        if index_path.exists():
            text = index_path.read_text(encoding="utf-8")
            brand_match = re.search(r'<title>[^—<]+ — ([^<]+) Wiki</title>', text)
            if brand_match:
                brand_name = brand_match.group(1).strip()
        script_dir = Path(__file__).parent
        subprocess.run([
            sys.executable, str(script_dir / "generate_html_wiki.py"),
            "--path", str(root),
            "--brand", brand_name
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass
        
    return 0


if __name__ == "__main__":
    sys.exit(main())
