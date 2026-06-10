#!/usr/bin/env python3
"""
append_html_log.py — Append a log entry to wiki-html/wiki/log.html.
"""

import argparse
import datetime as dt
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Append a log entry to wiki-html/wiki/log.html.",
    )
    parser.add_argument(
        "--path", default=".",
        help="Wiki root directory (default: current directory).",
    )
    parser.add_argument(
        "--action", required=True,
        help="The action performed (ingest, query, lint, update, sync).",
    )
    parser.add_argument(
        "--title", required=True,
        help="One-line summary title.",
    )
    parser.add_argument(
        "--details", default="",
        help="Optional paragraph details.",
    )
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    log_path = root / "wiki-html" / "wiki" / "log.html"
    
    if not log_path.exists():
        print(f"error: log.html not found at {log_path}", file=sys.stderr)
        return 1

    text = log_path.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    
    # Format entry as HTML using premium variables
    entry_html = [
        f'<div class="log-entry" style="margin-bottom: 20px; border-bottom: 1px solid var(--border-color); padding-bottom: 12px;">',
        f'  <h3 style="margin-top: 0; font-weight: 500;">[{today}] {args.action.upper()} | {args.title}</h3>'
    ]
    if args.details:
        entry_html.append(f'  <p style="color: var(--text-muted); font-size: 0.95rem;">{args.details}</p>')
    entry_html.append('</div>')
    
    entry_str = '\n'.join(entry_html)
    
    # Locate where to insert the log entry (directly inside <div class="wiki-body">)
    body_marker = '<div class="wiki-body">'
    idx = text.find(body_marker)
    
    if idx != -1:
        insert_point = idx + len(body_marker)
        new_text = text[:insert_point] + "\n" + entry_str + text[insert_point:]
        log_path.write_text(new_text, encoding="utf-8")
        print(f"Logged operation to log.html: [{today}] {args.action} | {args.title}")
        return 0
        
    print("error: could not locate wiki-body insertion point in log.html", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
