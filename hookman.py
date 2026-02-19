#!/usr/bin/env python3
"""hookman - Manage Git hooks across projects."""
import os
import shutil
import stat
import sys
from pathlib import Path

HOOKS_STORE = Path(os.environ.get("HOOKMAN_DIR", Path.home() / ".hookman"))
VALID_HOOKS = [
    "pre-commit", "prepare-commit-msg", "commit-msg", "post-commit",
    "pre-push", "pre-rebase", "post-merge", "post-checkout",
]

def init(project_dir: str = "."):
    """Initialize hookman in a git project."""
    hooks_dir = Path(project_dir) / ".git" / "hooks"
    if not hooks_dir.parent.exists():
        print("Error: not a git repository", file=sys.stderr)
        sys.exit(1)
    hooks_dir.mkdir(exist_ok=True)
    print(f"Initialized hookman in {Path(project_dir).resolve()}")

def install(hook_name: str, source: str, project_dir: str = "."):
    """Install a hook from the store or a file path."""
    if hook_name not in VALID_HOOKS:
        print(f"Unknown hook: {hook_name}. Valid: {VALID_HOOKS}", file=sys.stderr)
        sys.exit(1)
    src = Path(source)
    if not src.exists():
        src = HOOKS_STORE / hook_name / source
    if not src.exists():
        print(f"Hook source not found: {source}", file=sys.stderr)
        sys.exit(1)
    dest = Path(project_dir) / ".git" / "hooks" / hook_name
    shutil.copy2(src, dest)
    dest.chmod(dest.stat().st_mode | stat.S_IEXEC)
    print(f"Installed {hook_name} from {src}")

def list_hooks(project_dir: str = "."):
    """List installed hooks."""
    hooks_dir = Path(project_dir) / ".git" / "hooks"
    for hook in sorted(hooks_dir.iterdir()):
        if hook.name in VALID_HOOKS:
            size = hook.stat().st_size
            print(f"  {hook.name:24s}  {size:>6d} bytes")

def main():
    import argparse
    p = argparse.ArgumentParser(description="Manage Git hooks")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("init")
    inst = sub.add_parser("install")
    inst.add_argument("hook")
    inst.add_argument("source")
    sub.add_parser("list")
    args = p.parse_args()

    if args.cmd == "init":
        init()
    elif args.cmd == "install":
        install(args.hook, args.source)
    elif args.cmd == "list":
        list_hooks()
    else:
        p.print_help()

if __name__ == "__main__":
    main()
