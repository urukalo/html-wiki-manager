#!/usr/bin/env python3
"""
cli.py — Unified command-line interface for the HTML Wiki Manager.
"""

import argparse
import os
import sys
import subprocess
import http.server
import socketserver
import webbrowser
from pathlib import Path

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP Request Handler that suppresses standard console logging."""
    def log_message(self, format, *args):
        pass

def get_scripts_dir() -> Path:
    return Path(__file__).parent / "scripts"

def run_script(script_name: str, args_list: list[str]) -> int:
    script_path = get_scripts_dir() / script_name
    if not script_path.exists():
        print(f"Error: Script {script_name} not found at {script_path}", file=sys.stderr)
        return 1
    
    cmd = [sys.executable, str(script_path)] + args_list
    try:
        res = subprocess.run(cmd, check=False)
        return res.returncode
    except Exception as e:
        print(f"Error executing {script_name}: {e}", file=sys.stderr)
        return 1

def cmd_init(args) -> int:
    pass_args = ["--path", args.path]
    if args.brand:
        pass_args += ["--brand", args.brand]
    if args.theme:
        pass_args += ["--theme", args.theme]
    return run_script("init_html_wiki.py", pass_args)

def cmd_sync(args) -> int:
    return run_script("sync_codebase_wiki.py", ["--path", args.path])

def cmd_build(args) -> int:
    pass_args = ["--path", args.path]
    if args.brand:
        pass_args += ["--brand", args.brand]
    return run_script("generate_html_wiki.py", pass_args)

def cmd_lint(args) -> int:
    return run_script("lint_html_wiki.py", ["--path", args.path])

def cmd_serve(args) -> int:
    root_dir = Path(args.path).expanduser().resolve()
    html_dir = root_dir / "wiki-html"
    
    if not html_dir.exists():
        print(f"Error: wiki-html directory not found at {html_dir}.", file=sys.stderr)
        print("Please run 'init' or 'sync' first to scaffold and compile the wiki.", file=sys.stderr)
        return 1
    
    # SimpleHTTPRequestHandler serves files relative to current working directory
    original_cwd = os.getcwd()
    os.chdir(html_dir)
    
    socketserver.TCPServer.allow_reuse_address = True
    try:
        with socketserver.TCPServer(("", args.port), QuietHandler) as httpd:
            url = f"http://localhost:{args.port}/wiki/index.html"
            print(f"Serving HTML Wiki at {url}")
            print("Press Ctrl+C to stop the server.")
            
            # Open the local wiki page automatically in the user's default browser
            webbrowser.open(url)
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping preview server...")
    except Exception as e:
        print(f"Error starting preview server: {e}", file=sys.stderr)
        return 1
    finally:
        os.chdir(original_cwd)
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(
        description="HTML Wiki Manager — A unified CLI for managing personal codebase-aware HTML wikis.",
    )
    
    # Common/parent parser for shared arguments like --path
    parent_parser = argparse.ArgumentParser(add_help=False)
    parent_parser.add_argument(
        "--path", default=".",
        help="Wiki/Project root directory (default: current directory).",
    )
    
    subparsers = parser.add_subparsers(dest="command", title="subcommands", required=True)
    
    # 'init' subcommand
    parser_init = subparsers.add_parser(
        "init", parents=[parent_parser],
        help="Scaffold a new HTML wiki directory structure and base templates.",
    )
    parser_init.add_argument(
        "--brand",
        help="Brand name for the wiki header and title.",
    )
    parser_init.add_argument(
        "--theme",
        choices=["amber", "emerald", "indigo", "rose", "violet", "slate"],
        help="Theme colors (amber, emerald, indigo, rose, violet, slate).",
    )
    
    # 'sync' subcommand
    subparsers.add_parser(
        "sync", parents=[parent_parser],
        help="Scan project configurations, index packages, extract TODOs/FIXMEs, and compile pages.",
    )
    
    # 'build' subcommand
    parser_build = subparsers.add_parser(
        "build", parents=[parent_parser],
        help="Compile markdown sources under wiki/ into the HTML wiki.",
    )
    parser_build.add_argument(
        "--brand",
        help="Brand name for the wiki (auto-discovered if omitted).",
    )
    
    # 'lint' subcommand
    subparsers.add_parser(
        "lint", parents=[parent_parser],
        help="Verify wiki link integrity, detect orphan pages, and audit index drift.",
    )
    
    # 'serve' subcommand
    parser_serve = subparsers.add_parser(
        "serve", parents=[parent_parser],
        help="Start a lightweight local HTTP server to preview the wiki CORS-free.",
    )
    parser_serve.add_argument(
        "--port", type=int, default=8080,
        help="Port to serve the wiki on (default: 8080).",
    )
    
    args = parser.parse_args()
    
    # Route command to execution helper
    if args.command == "init":
        return cmd_init(args)
    elif args.command == "sync":
        return cmd_sync(args)
    elif args.command == "build":
        return cmd_build(args)
    elif args.command == "lint":
        return cmd_lint(args)
    elif args.command == "serve":
        return cmd_serve(args)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
