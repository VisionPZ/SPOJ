#!/usr/bin/env python3
"""Audit a SPOJ kit's hard-case manifest before submission."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spoj_hardcases import audit, read_manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--min-classes", type=int, default=12)
    parser.add_argument("--min-cases", type=int, default=12)
    parser.add_argument("--min-max-input", type=int, default=4096)
    parser.add_argument("--min-max-output", type=int, default=1024)
    parser.add_argument("--min-seeds", type=int, default=16)
    parser.add_argument("--require-extended", action="store_true")
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument("--require-manifest", action="store_true", default=True)
    parser.add_argument("--legacy", action="store_true",
                        help="allow a kit that predates the hard-case manifest")
    args = parser.parse_args()
    root = Path(args.root)
    if not (root / "in").is_dir():
        print(f"FAIL {root}: no in/ directory")
        return 2
    if read_manifest(root) is None and args.legacy:
        print(f"legacy kit {root}: manifest absent, allowed by --legacy")
        return 0
    errors, warnings = audit(root, args.min_classes, args.min_cases,
                             quiet=args.quiet, min_max_input=args.min_max_input,
                             min_max_output=args.min_max_output,
                             require_extended=args.require_extended,
                             min_random_seeds=args.min_seeds)
    if errors:
        return 3
    for warning in warnings:
        print(f"WARN {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
