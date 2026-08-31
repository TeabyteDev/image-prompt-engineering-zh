#!/usr/bin/env python3
"""Prepare a linted prompt package and iteration session without generating an image."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from compile_prompt import choose_profile, compile_spec, read_adapter, read_spec
from lint_reconstruction_spec import lint
from update_reconstruction_session import now, write_object


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--reference", required=True, help="Reference image path or immutable identifier.")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--adapter", type=Path)
    parser.add_argument("--profile", choices=["natural", "tags", "weighted-tags"])
    parser.add_argument("--target-score", type=int, default=60)
    parser.add_argument("--max-rounds", type=int, default=5)
    parser.add_argument("--min-best-improvement", type=int, default=5)
    parser.add_argument("--allow-warnings", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if args.adapter and args.profile:
        parser.error("Use either --adapter or --profile, not both.")
    if not 0 <= args.target_score <= 100 or args.max_rounds < 1 or args.min_best_improvement < 0:
        parser.error("Invalid score or round limits.")

    spec = read_spec(args.spec)
    lint_issues = lint(spec)
    errors = [item for item in lint_issues if item["severity"] == "error"]
    warnings = [item for item in lint_issues if item["severity"] == "warning"]
    if errors or (warnings and not args.allow_warnings):
        print(json.dumps({"prepared": False, "lint_issues": lint_issues}, ensure_ascii=False, indent=2))
        return 2

    adapter = read_adapter(args.adapter) if args.adapter else None
    profile = adapter["profile"] if adapter else choose_profile(spec, args.profile)
    package = compile_spec(
        spec,
        profile,
        supports_negative_prompt=adapter["supports_negative_prompt"] if adapter else profile != "natural",
        adapter=adapter,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    package_path = args.output_dir / "prompt-package.json"
    session_path = args.output_dir / "reconstruction-session.json"
    if session_path.exists() and not args.force:
        parser.error(f"Session already exists: {session_path}. Use --force to replace it.")
    write_object(
        package_path,
        {
            "spec_path": str(args.spec),
            "reference": args.reference,
            "lint_issues": lint_issues,
            "package": package,
        },
    )
    session: dict[str, Any] = {
        "schema_version": 1,
        "reference": args.reference,
        "target": package["target"],
        "target_score": args.target_score,
        "max_rounds": args.max_rounds,
        "min_best_improvement": args.min_best_improvement,
        "created_at": now(),
        "updated_at": now(),
        "rounds": [],
        "best": None,
        "stop": {"should_stop": False, "reason": "continue"},
        "prompt_package": str(package_path),
    }
    write_object(session_path, session)
    print(
        json.dumps(
            {
                "prepared": True,
                "prompt_package": str(package_path),
                "session": str(session_path),
                "lint_warnings_accepted": len(warnings),
                "profile": profile,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
