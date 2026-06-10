#!/usr/bin/env python3
"""
sync_codebase_wiki.py — Scan the project codebase and generate wiki documentation.
"""

import argparse
import os
import re
import sys
import shutil
import subprocess
from pathlib import Path

# Reuse HTML layout from init_html_wiki.py
from init_html_wiki import HTML_LAYOUT

def scan_language_stats(root: Path):
    stats = {}
    exclude_dirs = {
        "node_modules", ".git", "dist", "build", "wiki-html", "wiki", 
        "coverage", ".turbo", ".next", ".expo", ".claude", "bin", "obj",
        ".esbuild", ".build", "out", ".expo-shared", "venv", ".venv"
    }
    
    # Common extensions to count
    monitored_exts = {
        ".js", ".jsx", ".ts", ".tsx", ".py", ".go", ".rs", ".java", 
        ".c", ".cpp", ".h", ".cs", ".php", ".rb", ".swift", ".kt",
        ".css", ".html", ".md", ".json", ".yml", ".yaml"
    }

    for path in root.rglob('*'):
        if any(part in exclude_dirs for part in path.parts):
            continue
        if path.is_file():
            suffix = path.suffix.lower()
            if suffix not in monitored_exts:
                continue
            if suffix not in stats:
                stats[suffix] = {"files": 0, "lines": 0}
            stats[suffix]["files"] += 1
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
                stats[suffix]["lines"] += len(content.splitlines())
            except Exception:
                pass
    return stats


def scan_todos(root: Path):
    todos = []
    exclude_dirs = {
        "node_modules", ".git", "dist", "build", "wiki-html", "wiki", 
        "coverage", ".turbo", ".next", ".expo", ".claude", "bin", "obj",
        ".esbuild", ".build", "out", ".expo-shared", "venv", ".venv"
    }
    
    extensions = {
        ".js", ".jsx", ".ts", ".tsx", ".py", ".go", ".rs", ".java", 
        ".c", ".cpp", ".cs", ".php", ".rb", ".swift", ".kt",
        ".yml", ".yaml", ".json"
    }

    for path in root.rglob('*'):
        if any(part in exclude_dirs for part in path.parts):
            continue
        if path.is_file() and path.suffix in extensions:
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
                for i, line in enumerate(content.splitlines(), 1):
                    if not any(c in line for c in ('#', '//', '*', '<!--')):
                        continue
                    match = re.search(r'\b(TODO|FIXME)\b[:\s]*(.*)', line)
                    if match:
                        todo_type = match.group(1).upper()
                        todo_text = match.group(2).strip()
                        rel_path = path.relative_to(root)
                        todos.append({
                            "file": rel_path.as_posix(),
                            "line": i,
                            "type": todo_type,
                            "text": todo_text
                        })
            except Exception:
                pass
    return todos


def get_git_info(root: Path):
    try:
        # Check if git exists and is a repo
        if not (root / ".git").exists():
            return None
        
        # Get last 5 commits
        cmd = ["git", "log", "-n", "5", "--oneline"]
        res = subprocess.run(cmd, cwd=root, capture_output=True, text=True, check=True)
        return res.stdout.strip().splitlines()
    except Exception:
        return None


def detect_project_info(root: Path):
    info = {
        "name": root.name,
        "type": "Unknown",
        "version": "1.0.0",
        "description": "Codebase scanned and synced.",
        "packages": [],
        "dependencies": {},
        "configs": []
    }
    
    # Common config files detection
    config_files = [
        "package.json", "tsconfig.json", "turbo.json", "vite.config.js", 
        "serverless.yml", "Cargo.toml", "pyproject.toml", "requirements.txt",
        "webpack.config.js", ".gitignore", ".env.example"
    ]
    for conf in config_files:
        if (root / conf).exists():
            info["configs"].append(conf)
            
    # Node/NPM Monorepo or project detection
    pkg_json_path = root / "package.json"
    if pkg_json_path.exists():
        info["type"] = "Node.js"
        try:
            import json
            pkg = json.loads(pkg_json_path.read_text(encoding="utf-8", errors="ignore"))
            info["name"] = pkg.get("name", info["name"])
            info["version"] = pkg.get("version", info["version"])
            info["description"] = pkg.get("description", info["description"])
            info["dependencies"] = pkg.get("dependencies", {})
            
            # Check for monorepo workspaces
            workspaces = pkg.get("workspaces", [])
            if workspaces:
                info["type"] = "Node.js Monorepo"
                
            # Scan packages/ subdirectories if present
            pkgs_dir = root / "packages"
            if pkgs_dir.exists() and pkgs_dir.is_dir():
                for sub in pkgs_dir.iterdir():
                    if sub.is_dir() and (sub / "package.json").exists():
                        sub_pkg = json.loads((sub / "package.json").read_text(encoding="utf-8", errors="ignore"))
                        info["packages"].append({
                            "name": sub_pkg.get("name", sub.name),
                            "version": sub_pkg.get("version", "1.0.0"),
                            "path": f"packages/{sub.name}",
                            "dependencies": sub_pkg.get("dependencies", {})
                        })
        except Exception:
            pass
            
    # Python detection
    elif (root / "requirements.txt").exists() or (root / "pyproject.toml").exists():
        info["type"] = "Python"
        
    # Rust detection
    elif (root / "Cargo.toml").exists():
        info["type"] = "Rust"
        
    return info


def build_relative_link(depth: int, target: str) -> str:
    return ("../" * depth) + target


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scan the project codebase and update the HTML wiki.",
    )
    parser.add_argument(
        "--path", default=".",
        help="Wiki/Project root directory (default: current directory).",
    )
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    html_root = root / "wiki-html"
    wiki_dir = html_root / "wiki"
    raw_dir = root / "wiki" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    if not html_root.exists():
        print(f"error: html wiki structure not initialized. Run init_html_wiki.py first.", file=sys.stderr)
        return 1

    print("Step 1: Discovering project details...")
    proj_info = detect_project_info(root)
    lang_stats = scan_language_stats(root)
    todo_list = scan_todos(root)
    git_commits = get_git_info(root)
    
    # Determine Brand Name
    brand_name = proj_info["name"].replace("-", " ").replace("_", " ").capitalize()
    
    print("Step 2: Copying AI instructions and project documentation...")
    # Copy root CLAUDE.md to raw
    if (root / "CLAUDE.md").exists():
        shutil.copy2(root / "CLAUDE.md", raw_dir / "root-CLAUDE.md")
        print("Copied root CLAUDE.md to raw/")
        
    if (root / "PR_REVIEW_FINDINGS.md").exists():
        shutil.copy2(root / "PR_REVIEW_FINDINGS.md", raw_dir / "root-PR_REVIEW_FINDINGS.md")
        
    # Copy docs/ folder if exists
    docs_dir = root / "docs"
    if docs_dir.exists() and docs_dir.is_dir():
        raw_docs_dir = raw_dir / "docs"
        raw_docs_dir.mkdir(exist_ok=True)
        for path in docs_dir.rglob('*.md'):
            rel_path = path.relative_to(docs_dir)
            target_path = raw_docs_dir / rel_path
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target_path)
        print("Copied docs/*.md files to raw/docs/")

    print("Step 3: Creating raw codebase-scan-results.md...")
    # Compile markdown output
    md_lines = [
        f"# Codebase Scan Results: {proj_info['name']}",
        "",
        "## General Metadata",
        f"- **Project Name**: {proj_info['name']}",
        f"- **Project Type**: {proj_info['type']}",
        f"- **Version**: {proj_info['version']}",
        f"- **Description**: {proj_info['description']}",
        "",
        "## Detected Configurations",
        ", ".join([f"`{c}`" for c in proj_info["configs"]]) if proj_info["configs"] else "None",
        ""
    ]
    
    if proj_info["packages"]:
        md_lines.append("## Monorepo Packages")
        for pkg in proj_info["packages"]:
            md_lines.append(f"- **{pkg['name']}** ({pkg['version']}) at `{pkg['path']}`")
        md_lines.append("")
        
    md_lines.append("## Language Composition")
    md_lines.append("| Extension | File Count | Line Count |")
    md_lines.append("|---|---|---|")
    for ext, val in sorted(lang_stats.items(), key=lambda x: x[1]["lines"], reverse=True):
        md_lines.append(f"| `{ext}` | {val['files']} | {val['lines']} |")
    md_lines.append("")
    
    if git_commits:
        md_lines.append("## Recent Commits")
        for commit in git_commits:
            md_lines.append(f"- {commit}")
        md_lines.append("")
        
    todo_count = sum(1 for x in todo_list if x["type"] == "TODO")
    fixme_count = sum(1 for x in todo_list if x["type"] == "FIXME")
    
    # Group todos by file
    grouped_todos = {}
    for item in todo_list:
        filename = item["file"]
        if filename not in grouped_todos:
            grouped_todos[filename] = []
        grouped_todos[filename].append(item)

    md_lines.append("## Codebase Tasks (TODOs / FIXMEs)")
    md_lines.append(f"**Total Tasks**: {len(todo_list)} (TODOs: {todo_count}, FIXMEs: {fixme_count})")
    md_lines.append("")
    if todo_list:
        for filename, items in sorted(grouped_todos.items()):
            md_lines.append(f"### `{filename}`")
            for item in items:
                md_lines.append(f"- **{item['type']}** [Line {item['line']}](file://{root}/{item['file']}#L{item['line']}): {item['text']}")
            md_lines.append("")
    else:
        md_lines.append("No open tasks found in comments.")
    md_lines.append("")
    
    scan_md_path = raw_dir / "codebase-scan-results.md"
    scan_md_path.write_text("\n".join(md_lines), encoding="utf-8")
    print("Wrote raw scan results to raw/codebase-scan-results.md")

    print("Step 4: Compiling HTML Codebase Report and Entities...")
    
    # Ensure source wiki directories exist
    (root / "wiki" / "wiki" / "sources").mkdir(parents=True, exist_ok=True)
    (root / "wiki" / "wiki" / "entities").mkdir(parents=True, exist_ok=True)
    (root / "wiki" / "wiki" / "reports").mkdir(parents=True, exist_ok=True)
    
    # 4.1 Generate codebase-scan-results.html in sources/
    # Map markdown tables/lists/headers of scan results to semantic HTML
    report_html_body = []
    report_html_body.append(f'<div class="infobox"><div class="infobox-title">{proj_info["name"]} Scan</div><table>')
    report_html_body.append(f'<tr><th>Type</th><td>{proj_info["type"]}</td></tr>')
    report_html_body.append(f'<tr><th>Version</th><td>{proj_info["version"]}</td></tr>')
    report_html_body.append(f'<tr><th>Open Tasks</th><td>{len(todo_list)}</td></tr>')
    report_html_body.append('</table></div>')
    
    report_html_body.append('<h2>General Metadata</h2>')
    report_html_body.append('<ul>')
    report_html_body.append(f'<li><strong>Project Type:</strong> {proj_info["type"]}</li>')
    report_html_body.append(f'<li><strong>Version:</strong> {proj_info["version"]}</li>')
    report_html_body.append(f'<li><strong>Description:</strong> {proj_info["description"]}</li>')
    report_html_body.append('</ul>')
    
    report_html_body.append('<h2>Language Composition</h2>')
    report_html_body.append('<table class="wikitable"><thead><tr><th>Extension</th><th>File Count</th><th>Line Count</th></tr></thead><tbody>')
    for ext, val in sorted(lang_stats.items(), key=lambda x: x[1]["lines"], reverse=True):
        report_html_body.append(f'<tr><td><code>{ext}</code></td><td>{val["files"]}</td><td>{val["lines"]}</td></tr>')
    report_html_body.append('</tbody></table>')
    
    if git_commits:
        report_html_body.append('<h2>Recent Commits</h2>')
        report_html_body.append('<ul>')
        for commit in git_commits:
            report_html_body.append(f'<li>{commit}</li>')
        report_html_body.append('</ul>')
        
    report_html_body.append('<h2>Codebase Tasks (TODOs / FIXMEs)</h2>')
    if todo_list:
        report_html_body.append('<div class="task-badge-container">')
        report_html_body.append(f'  <span class="badge badge-todo">TODOs: {todo_count}</span>')
        report_html_body.append(f'  <span class="badge badge-fixme">FIXMEs: {fixme_count}</span>')
        report_html_body.append('</div>')
        
        for filename, items in sorted(grouped_todos.items()):
            file_todo = sum(1 for i in items if i["type"] == "TODO")
            file_fixme = sum(1 for i in items if i["type"] == "FIXME")
            
            badge_str = ""
            if file_todo > 0:
                badge_str += f'<span class="badge badge-todo" style="margin-left: 8px; font-size: 0.7rem; padding: 2px 4px;">{file_todo} TODO</span>'
            if file_fixme > 0:
                badge_str += f'<span class="badge badge-fixme" style="margin-left: 8px; font-size: 0.7rem; padding: 2px 4px;">{file_fixme} FIXME</span>'
                
            report_html_body.append(f'<details class="task-group">')
            report_html_body.append(f'  <summary><code>{filename}</code> {badge_str}</summary>')
            report_html_body.append(f'  <ul class="task-list">')
            for item in items:
                badge_class = "badge-todo" if item["type"] == "TODO" else "badge-fixme"
                file_link = f'<a href="file://{root}/{item["file"]}#L{item["line"]}">Line {item["line"]}</a>'
                report_html_body.append(f'    <li class="task-item">')
                report_html_body.append(f'      <span class="badge {badge_class}">{item["type"]}</span>')
                report_html_body.append(f'      <span class="task-line">{file_link}</span>')
                report_html_body.append(f'      <span class="task-text">{item["text"]}</span>')
                report_html_body.append(f'    </li>')
            report_html_body.append(f'  </ul>')
            report_html_body.append(f'</details>')
    else:
        report_html_body.append('<p>No open tasks found in comments.</p>')
           # Write to sources/codebase-scan-results.md inside the markdown source wiki folder
    scan_md_body = []
    scan_md_body.append("---")
    scan_md_body.append("kind: source")
    scan_md_body.append("type: codebase-scan")
    scan_md_body.append(f"raw: ../../raw/codebase-scan-results.md")
    scan_md_body.append("---")
    scan_md_body.append("")
    scan_md_body.append("# Codebase Scan Results")
    scan_md_body.append("")
    scan_md_body.append("\n".join(report_html_body))
    
    (root / "wiki" / "wiki" / "sources" / "codebase-scan-results.md").write_text("\n".join(scan_md_body), encoding="utf-8")
    print("Compiled codebase-scan-results.md in wiki/sources/")
    
    # 4.2 Auto-generate Entity pages for packages (if monorepo)
    for pkg in proj_info["packages"]:
        pkg_slug = "package-" + pkg["name"].split("/")[-1].replace("@", "")
        pkg_body = []
        pkg_body.append("---")
        pkg_body.append("kind: entity")
        pkg_body.append("type: package")
        pkg_body.append(f"version: {pkg['version']}")
        pkg_body.append(f"path: {pkg['path']}")
        pkg_body.append("---")
        pkg_body.append("")
        pkg_body.append(f"# Package: {pkg['name']}")
        pkg_body.append("")
        pkg_body.append('<div class="infobox">')
        pkg_body.append(f'<div class="infobox-title">{pkg["name"]}</div>')
        pkg_body.append('<table>')
        pkg_body.append(f'<tr><th>Version</th><td>{pkg["version"]}</td></tr>')
        pkg_body.append(f'<tr><th>Path</th><td><code>{pkg["path"]}</code></td></tr>')
        pkg_body.append('</table>')
        pkg_body.append('</div>')
        pkg_body.append("")
        pkg_body.append('## Overview')
        pkg_body.append(f'Monorepo package <code>{pkg["name"]}</code>, located at <code>{pkg["path"]}</code>.')
        
        if pkg["dependencies"]:
            pkg_body.append("")
            pkg_body.append('## Dependencies')
            pkg_body.append('<ul>')
            for dep, ver in pkg["dependencies"].items():
                pkg_body.append(f'<li><code>{dep}</code>: {ver}</li>')
            pkg_body.append('</ul>')
            
        (root / "wiki" / "wiki" / "entities" / f"{pkg_slug}.md").write_text("\n".join(pkg_body), encoding="utf-8")
        print(f"Generated Entity page: entities/{pkg_slug}.md")

    # 4.3 Write a codebase report in reports/
    report_body = []
    report_body.append('<h2>Codebase Architecture Dashboard</h2>')
    report_body.append('<p>Automated summary of the project architecture and file stats.</p>')
    report_body.append('<table class="wikitable">')
    report_body.append(f'<tr><th>Metric</th><th>Value</th></tr>')
    report_body.append(f'<tr><td>Project Name</td><td>{proj_info["name"]}</td></tr>')
    report_body.append(f'<tr><td>Project Architecture</td><td>{proj_info["type"]}</td></tr>')
    report_body.append(f'<tr><td>Configuration Files</td><td>{", ".join(proj_info["configs"])}</td></tr>')
    report_body.append(f'<tr><td>Total Monorepo Packages</td><td>{len(proj_info["packages"])}</td></tr>')
    report_body.append(f'<tr><td>Total Language Extensions</td><td>{len(lang_stats)}</td></tr>')
    report_body.append(f'<tr><td>Total Codebase Tasks (TODOs)</td><td>{len(todo_list)}</td></tr>')
    report_body.append('</table>')

    report_md_body = []
    report_md_body.append("---")
    report_md_body.append("kind: report")
    report_md_body.append("type: architecture-summary")
    report_md_body.append("---")
    report_md_body.append("")
    report_md_body.append("# Codebase Report")
    report_md_body.append("")
    report_md_body.append("\n".join(report_body))
    
    (root / "wiki" / "wiki" / "reports" / "codebase-report.md").write_text("\n".join(report_md_body), encoding="utf-8")
    print("Compiled codebase-report.md in wiki/reports/")

    print("Step 5: Updating index and log files...")
    script_dir = Path(__file__).parent
    
    # Update Index for codebase scan results (Sources)
    subprocess.run([
        sys.executable, str(script_dir / "update_html_index.py"),
        "--path", str(root),
        "--category", "Sources",
        "--title", "Codebase Scan Results",
        "--page-path", "sources/codebase-scan-results.html",
        "--summary", f"Automated codebase metadata audit. Open Tasks: {len(todo_list)}"
    ], check=True)
    
    # Update Index for codebase report (Reports)
    subprocess.run([
        sys.executable, str(script_dir / "update_html_index.py"),
        "--path", str(root),
        "--category", "Reports",
        "--title", "Codebase Report",
        "--page-path", "reports/codebase-report.html",
        "--summary", "Automated architecture and file metrics dashboard."
    ], check=True)
    
    # Update Index for monorepo packages (Entities)
    for pkg in proj_info["packages"]:
        pkg_slug = "package-" + pkg["name"].split("/")[-1].replace("@", "")
        subprocess.run([
            sys.executable, str(script_dir / "update_html_index.py"),
            "--path", str(root),
            "--category", "Entities",
            "--title", f"Package: {pkg['name']}",
            "--page-path", f"entities/{pkg_slug}.html",
            "--summary", f"Monorepo module version {pkg['version']} at {pkg['path']}"
        ], check=True)

    # Append Log
    subprocess.run([
        sys.executable, str(script_dir / "append_html_log.py"),
        "--path", str(root),
        "--action", "sync",
        "--title", "Codebase sync audit execution",
        "--details", f"Scanned project structure of type '{proj_info['type']}' containing {len(proj_info['packages'])} packages. Cataloged {len(todo_list)} TODO comments. Scanned files recursively."
    ], check=True)

    # Re-write hot.md to capture the vault state
    hot_md_lines = [
        "---",
        "type: hot",
        "domain: meta",
        "---",
        "",
        "# Hot Cache",
        "",
        "Active development focus, tasks, and recent ingests.",
        "",
        "## Vault State",
        "",
        "| Statistic | Value |",
        "|---|---|",
        "| Recent Sync | Codebase scan & audit |",
        f"| Project Structure | {proj_info['type']} ({proj_info['version']}) |",
        f"| Monorepo Packages | {len(proj_info['packages'])} |",
        f"| Open Codebase Tasks | {len(todo_list)} |",
        "",
        "## Active Focus",
        "",
        f"Last Sync generated **{len(proj_info['packages'])} package entities** and logged **{len(todo_list)} tasks**. Review the [Codebase Report](reports/codebase-report.md) dashboard or click directly into the [Codebase Scan Results](sources/codebase-scan-results.md) details."
    ]
    (root / "wiki" / "wiki" / "hot.md").write_text("\n".join(hot_md_lines), encoding="utf-8")
    print("Rewrote hot.md source cache.")
    
    # Run compiler at the end to build/update the entire site consistencies
    try:
        subprocess.run([
            sys.executable, str(script_dir / "generate_html_wiki.py"),
            "--path", str(root),
            "--brand", brand_name
        ], check=True)
        print("Compiled the HTML wiki successfully from markdown sources.")
    except Exception as e:
        print(f"Warning: failed to run compiler: {e}")
    
    print("Success! Codebase sync complete.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
