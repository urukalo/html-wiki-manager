#!/usr/bin/env python3
"""
lint_html_wiki.py — Scan HTML wiki and verify link integrity, orphan pages, and index drift.
"""

import argparse
import datetime as dt
import re
import sys
import subprocess
from pathlib import Path

# Reuse HTML layout from init_html_wiki.py
from init_html_wiki import HTML_LAYOUT

def extract_links(html_content: str) -> list[str]:
    # Strip HTML comments to avoid parsing placeholder links
    html_content = re.sub(r'<!--.*?-->', '', html_content, flags=re.DOTALL)
    # Extract all href attributes
    hrefs = re.findall(r'href=["\']([^"\']+)["\']', html_content)
    local_links = []
    for h in hrefs:
        # Ignore external links, mailto, vscode, files, and fragment identifiers
        if h.startswith(("http://", "https://", "mailto:", "tel:", "vscode:", "file:", "#")):
            continue
        # Strip fragment from target
        target = h.split("#")[0]
        if target:
            local_links.append(target)
    return local_links


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify HTML wiki link integrity, orphan pages, and index drift.",
    )
    parser.add_argument(
        "--path", default=".",
        help="Wiki root directory (default: current directory).",
    )
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    wiki_dir = root / "wiki-html" / "wiki"
    html_root = root / "wiki-html"
    
    if not wiki_dir.exists():
        print(f"error: wiki-html not found at {wiki_dir}", file=sys.stderr)
        return 1

    print("Running HTML Wiki Integrity Check...")
    
    # 1. Gather all HTML files in categorical subdirectories
    subdirs = ["concepts", "entities", "sources", "notes", "reports"]
    all_pages = {}
    for sub in subdirs:
        dir_path = wiki_dir / sub
        if dir_path.exists() and dir_path.is_dir():
            for p in dir_path.rglob("*.html"):
                if p.name == "index.html" or "lint-" in p.name:
                    continue
                rel = p.relative_to(wiki_dir).as_posix()
                all_pages[rel] = p

    # Also add index, log, hot
    system_pages = ["index.html", "log.html", "hot.html"]
    for sys_p in system_pages:
        if (wiki_dir / sys_p).exists():
            all_pages[sys_p] = wiki_dir / sys_p

    # 2. Trace links and check for broken targets
    broken_links = []
    incoming_links = {p: set() for p in all_pages}
    
    for rel_path, file_path in all_pages.items():
        try:
            content = file_path.read_text(encoding="utf-8")
            links = extract_links(content)
            for link in links:
                # Resolve link relative to the current file's directory
                resolved_path = (file_path.parent / link).resolve()
                
                # Check if it is inside the html-wiki directory (wiki-html/)
                try:
                    resolved_path.relative_to(html_root)
                except ValueError:
                    broken_links.append({
                        "source": rel_path,
                        "link": link,
                        "reason": "Points outside HTML wiki root"
                    })
                    continue
                
                # Check if file exists
                if not resolved_path.exists() or not resolved_path.is_file():
                    broken_links.append({
                        "source": rel_path,
                        "link": link,
                        "reason": "File does not exist"
                    })
                else:
                    # Trace incoming links for orphan checking if it's under wiki_dir
                    try:
                        resolved_rel = resolved_path.relative_to(wiki_dir).as_posix()
                        if resolved_rel in incoming_links:
                            incoming_links[resolved_rel].add(rel_path)
                    except ValueError:
                        pass
        except Exception as e:
            print(f"Warning: failed to read {rel_path}: {e}")

    # 3. Find Orphans (pages with no incoming links, excluding index, log, hot, and reports)
    orphans = []
    for rel_path in all_pages:
        # Ignore system pages and reports from orphan checks
        if rel_path in system_pages or rel_path.startswith("reports/"):
            continue
        if not incoming_links[rel_path]:
            orphans.append(rel_path)

    # 4. Check Index Drift (pages that exist but aren't linked in index.html, or index links that are broken)
    index_path = wiki_dir / "index.html"
    index_content = index_path.read_text(encoding="utf-8")
    index_links = set(extract_links(index_content))
    
    index_links_resolved = set()
    for l in index_links:
        # resolve relative to wiki_dir
        res = (wiki_dir / l).resolve()
        try:
            res_rel = res.relative_to(wiki_dir).as_posix()
            index_links_resolved.add(res_rel)
        except ValueError:
            pass

    missing_from_index = []
    for rel_path in all_pages:
        if rel_path in system_pages or rel_path.startswith("reports/"):
            continue
        if rel_path not in index_links_resolved:
            missing_from_index.append(rel_path)

    # 5. Build beautiful HTML report
    today = dt.date.today().isoformat()
    report_title = f"Lint Report {today}"
    
    report_body = []
    report_body.append("<h2>Wiki Quality Audit Results</h2>")
    
    # Summary Table
    report_body.append('<table class="wikitable">')
    report_body.append(f'<tr><th>Metric</th><th>Count</th><th>Status</th></tr>')
    report_body.append(f'<tr><td>Total Pages Analyzed</td><td>{len(all_pages)}</td><td>✔️ OK</td></tr>')
    
    broken_status = "❌ Issues Found" if broken_links else "✔️ Clear"
    report_body.append(f'<tr><td>Broken Links</td><td>{len(broken_links)}</td><td>{broken_status}</td></tr>')
    
    orphan_status = "⚠️ Warnings" if orphans else "✔️ Clear"
    report_body.append(f'<tr><td>Orphan Pages</td><td>{len(orphans)}</td><td>{orphan_status}</td></tr>')
    
    drift_status = "⚠️ Mismatch" if missing_from_index else "✔️ Sync"
    report_body.append(f'<tr><td>Pages Missing from Index</td><td>{len(missing_from_index)}</td><td>{drift_status}</td></tr>')
    report_body.append('</table>')
    
    # Detailed Broken Links
    report_body.append('<h2>Broken Links Details</h2>')
    if broken_links:
        report_body.append('<table class="wikitable"><thead><tr><th>Source Page</th><th>Broken Link Target</th><th>Reason</th></tr></thead><tbody>')
        for item in broken_links:
            report_body.append(f'<tr><td><code>{item["source"]}</code></td><td><code>{item["link"]}</code></td><td>{item["reason"]}</td></tr>')
        report_body.append('</tbody></table>')
    else:
        report_body.append('<p class="alert alert-tip">No broken links found! All internal references resolved successfully.</p>')
        
    # Detailed Orphans
    report_body.append('<h2>Orphan Pages Details</h2>')
    if orphans:
        report_body.append('<ul>')
        for item in orphans:
            report_body.append(f'<li><code>{item}</code></li>')
        report_body.append('</ul>')
        report_body.append('<p><em>Orphan pages exist on disk but have no other wiki pages linking to them. Link them from a relevant concept or entity page.</em></p>')
    else:
        report_body.append('<p class="alert alert-tip">No orphan pages found! Every document is cross-referenced.</p>')
        
    # Detailed Index Drift
    report_body.append('<h2>Index Mismatch Details</h2>')
    if missing_from_index:
        report_body.append('<ul>')
        for item in missing_from_index:
            report_body.append(f'<li><code>{item}</code></li>')
        report_body.append('</ul>')
        report_body.append('<p><em>These files exist in categorical directories but are not linked from main index.html page. Add them using update_html_index.py.</em></p>')
    else:
        report_body.append('<p class="alert alert-tip">Index matches directory structure perfectly! No drift detected.</p>')

    # Write report file
    report_filename = f"lint-{today}.html"
    report_path = wiki_dir / "reports" / report_filename
    
    # brand
    brand_match = re.search(r'<title>[^—<]+ — ([^<]+) Wiki</title>', index_content)
    brand_name = brand_match.group(1).strip() if brand_match else "Project"
    
    html = HTML_LAYOUT.format(
        title=report_title,
        brand=brand_name,
        index_path="../index.html",
        hot_path="../hot.html",
        log_path="../log.html",
        wiki_rel_path="../",
        css_path="../style.css",
        search_index_path="../search-index.js",
        wiki_js_path="../wiki.js",
        body="\n".join(report_body)
    )
    
    report_path.write_text(html, encoding="utf-8")
    print(f"Lint report saved to reports/{report_filename}")

    # Update Index (Reports category)
    script_dir = Path(__file__).parent
    subprocess.run([
        sys.executable, str(script_dir / "update_html_index.py"),
        "--path", str(root),
        "--category", "Reports",
        "--title", f"Lint Check {today}",
        "--page-path", f"reports/{report_filename}",
        "--summary", f"Quality check. Broken: {len(broken_links)}, Orphans: {len(orphans)}, Missing Index: {len(missing_from_index)}"
    ], check=True)
    
    # Log operation
    subprocess.run([
        sys.executable, str(script_dir / "append_html_log.py"),
        "--path", str(root),
        "--action", "lint",
        "--title", f"HTML wiki integrity check run",
        "--details", f"Verified links across {len(all_pages)} files. Flagged {len(broken_links)} broken links, {len(orphans)} orphans, and {len(missing_from_index)} missing index items."
    ], check=True)

    print("Success! Lint check complete.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
