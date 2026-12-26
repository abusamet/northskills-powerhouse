# SPDX-License-Identifier: MIT
# Author: Abu Samet Ibna Haque
"""Command line interface for NorthSkills Powerhouse."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import (bundle, export_catalog, get_skill, install, load_registry,
                   render_dashboard, render_skill_md, scaffold, search, stats,
                   validate_registry, validate_skill)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="northskills",
        description="NorthSkills Powerhouse — 2,800+ original agent skills: search, validate, install, bundle.")
    p.add_argument("--version", action="version", version=f"northskills {__version__}")
    p.add_argument("--root", default="", help="repo root containing skills/registry")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="list skills"); s.add_argument("--category", default=""); s.add_argument("--limit", type=int, default=30)
    s = sub.add_parser("search", help="search skills"); s.add_argument("query"); s.add_argument("--category", default=""); s.add_argument("--tag", default=""); s.add_argument("--limit", type=int, default=30)
    s = sub.add_parser("show", help="show one skill as SKILL.md"); s.add_argument("slug")
    sub.add_parser("stats", help="registry statistics")
    s = sub.add_parser("validate", help="safety-review the registry"); s.add_argument("--strict", action="store_true")
    s = sub.add_parser("install", help="materialize SKILL.md folder(s)")
    s.add_argument("slug", nargs="?", default=""); s.add_argument("--category", default=""); s.add_argument("--all", action="store_true"); s.add_argument("--target", default="./my-skills")
    s = sub.add_parser("bundle", help="zip/tar.gz selected skills")
    s.add_argument("slug", nargs="?", default=""); s.add_argument("--category", default=""); s.add_argument("--all", action="store_true"); s.add_argument("--out", default="northskills-bundle.zip")
    s = sub.add_parser("export", help="export catalog md/json/html"); s.add_argument("--format", choices=["md", "json", "html"], default="md"); s.add_argument("--out", default="")
    s = sub.add_parser("dashboard", help="write offline HTML dashboard"); s.add_argument("--out", default="dashboard.html")
    s = sub.add_parser("new", help="scaffold a new skill entry (JSON line)")
    s.add_argument("name"); s.add_argument("--category", default="productivity"); s.add_argument("--description", required=True)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.root) if args.root else None
    if args.cmd == "new":
        entry = scaffold(args.name, args.category, args.description)
        print(json.dumps(entry, ensure_ascii=False))
        print("# Append the line above to skills/registry/<category>.jsonl, then run: northskills validate", file=sys.stderr)
        return 0
    skills = load_registry(root)
    if args.cmd == "list":
        rows = search(skills, category=args.category, limit=args.limit)
        for s in rows:
            print(f"{s['slug']}\t{s['category']}\t{s['name']}")
        print(f"-- {len(rows)} shown of {len(skills)} skills")
    elif args.cmd == "search":
        rows = search(skills, args.query, args.category, args.tag, args.limit)
        for s in rows:
            print(f"{s['slug']}\t{s['category']}\t{s['name']}")
        print(f"-- {len(rows)} match(es)")
    elif args.cmd == "show":
        one = get_skill(skills, args.slug)
        if one is None:
            print(f"skill not found: {args.slug}", file=sys.stderr); return 2
        print(render_skill_md(one))
    elif args.cmd == "stats":
        st = stats(skills)
        print(f"Total skills: {st['total_skills']}")
        print(f"Categories: {st['category_count']}")
        for cat, n in st["categories"].items():
            print(f"  {cat}: {n}")
        print(f"Safety: {st['safety']}")
    elif args.cmd == "validate":
        review = validate_registry(skills)
        print(f"Reviewed {review.total} skills — safety score {review.score}/100, "
              f"{len(review.errors)} error(s), {len(review.warnings)} warning(s)")
        for f in review.errors[:20]:
            print(f"ERROR {f.slug}: {f.message}")
        for f in review.warnings[:20]:
            print(f"WARN {f.slug}: {f.message}")
        if review.errors or (args.strict and review.warnings):
            return 2
    elif args.cmd == "install":
        try:
            written = install(skills, Path(args.target), args.slug, args.category, args.all)
        except (KeyError, ValueError) as exc:
            print(str(exc), file=sys.stderr); return 2
        print(f"Installed {len(written)} skill(s) into {args.target}")
        for path in written[:5]:
            print(f"  {path}")
    elif args.cmd == "bundle":
        try:
            out = bundle(skills, Path(args.out), args.slug, args.category, args.all)
        except (KeyError, ValueError) as exc:
            print(str(exc), file=sys.stderr); return 2
        print(f"Bundle written: {out} ({out.stat().st_size} bytes)")
    elif args.cmd == "export":
        text = export_catalog(skills, args.format)
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8")
            print(f"Catalog written: {args.out}")
        else:
            print(text)
    elif args.cmd == "dashboard":
        Path(args.out).write_text(render_dashboard(skills), encoding="utf-8")
        print(f"Dashboard written: {args.out} ({len(skills)} skills)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
