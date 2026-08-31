#!/usr/bin/env python3
"""Persist reviewed reconstruction rounds and deterministically choose the best one."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


LIMITS = {
    "composition": 30,
    "subject": 30,
    "light_environment": 20,
    "style_material": 20,
}


def now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def read_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def write_object(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def strings(value: Any, field: str, *, required: bool = False) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise ValueError(f"'{field}' must be an array of non-empty strings.")
    if required and not value:
        raise ValueError(f"'{field}' must contain at least one item.")
    return [item.strip() for item in value]


def issue(severity: str, code: str, message: str) -> dict[str, str]:
    return {"severity": severity, "code": code, "message": message}


def validate_round(raw: dict[str, Any], number: int) -> dict[str, Any]:
    candidate = raw.get("candidate")
    if not isinstance(candidate, str) or not candidate.strip():
        raise ValueError("Round needs a non-empty 'candidate' string.")
    breakdown = raw.get("breakdown")
    if not isinstance(breakdown, dict) or set(breakdown) != set(LIMITS):
        raise ValueError(f"Round breakdown must have exactly: {', '.join(LIMITS)}.")
    normalized: dict[str, int] = {}
    for key, maximum in LIMITS.items():
        score = breakdown[key]
        if not isinstance(score, int) or not 0 <= score <= maximum:
            raise ValueError(f"'{key}' must be an integer between 0 and {maximum}.")
        normalized[key] = score
    largest_mismatches = strings(raw.get("largest_mismatches", []), "largest_mismatches", required=True)
    prompt_delta = strings(raw.get("prompt_delta", []), "prompt_delta", required=True)
    parameter_delta = raw.get("parameter_delta", {})
    control_delta = raw.get("control_delta", {})
    if not isinstance(parameter_delta, dict):
        raise ValueError("'parameter_delta' must be an object.")
    if not isinstance(control_delta, dict):
        raise ValueError("'control_delta' must be an object.")
    return {
        "round": number,
        "candidate": candidate.strip(),
        "score": sum(normalized.values()),
        "breakdown": normalized,
        "largest_mismatches": largest_mismatches,
        "prompt_delta": prompt_delta,
        "parameter_delta": parameter_delta,
        "control_delta": control_delta,
        "reviewed_at": now(),
    }


def evaluate_stop(session: dict[str, Any]) -> dict[str, Any]:
    rounds = session["rounds"]
    if not rounds:
        return {"should_stop": False, "reason": "continue"}
    best_scores: list[int] = []
    running_best = 0
    for item in rounds:
        running_best = max(running_best, item["score"])
        best_scores.append(running_best)
    if running_best >= session["target_score"]:
        return {"should_stop": True, "reason": "target_reached"}
    if len(rounds) >= session["max_rounds"]:
        return {"should_stop": True, "reason": "max_rounds_reached"}
    if len(best_scores) >= 3:
        latest_gain = best_scores[-1] - best_scores[-2]
        prior_gain = best_scores[-2] - best_scores[-3]
        if latest_gain < session["min_best_improvement"] and prior_gain < session["min_best_improvement"]:
            return {"should_stop": True, "reason": "stalled", "gains": [prior_gain, latest_gain]}
    return {"should_stop": False, "reason": "continue"}


def refresh(session: dict[str, Any]) -> None:
    rounds = session["rounds"]
    best = max(rounds, key=lambda item: (item["score"], -item["round"]), default=None)
    session["best"] = best
    session["stop"] = evaluate_stop(session)
    session["updated_at"] = now()


def audit_session(session: dict[str, Any]) -> list[dict[str, str]]:
    """Validate persisted session invariants without changing its contents."""
    issues: list[dict[str, str]] = []
    rounds = session.get("rounds")
    if not isinstance(rounds, list):
        return [issue("error", "invalid_rounds", "'rounds' must be an array.")]
    seen_candidates: set[str] = set()
    for position, round_data in enumerate(rounds, start=1):
        if not isinstance(round_data, dict):
            issues.append(issue("error", "invalid_round", f"Round {position} is not an object."))
            continue
        if round_data.get("round") != position:
            issues.append(issue("error", "nonsequential_round", f"Round at position {position} declares round={round_data.get('round')!r}."))
        candidate = round_data.get("candidate")
        if not isinstance(candidate, str) or not candidate.strip():
            issues.append(issue("error", "invalid_candidate", f"Round {position} has no non-empty candidate."))
        elif candidate in seen_candidates:
            issues.append(issue("error", "duplicate_candidate", f"Round {position} reuses candidate '{candidate}'."))
        else:
            seen_candidates.add(candidate)
        breakdown = round_data.get("breakdown")
        if not isinstance(breakdown, dict) or set(breakdown) != set(LIMITS):
            issues.append(issue("error", "invalid_breakdown", f"Round {position} has an invalid breakdown."))
        elif all(isinstance(breakdown.get(key), int) and 0 <= breakdown[key] <= maximum for key, maximum in LIMITS.items()):
            expected_score = sum(breakdown.values())
            if round_data.get("score") != expected_score:
                issues.append(issue("error", "score_mismatch", f"Round {position} score does not equal its breakdown total."))
        else:
            issues.append(issue("error", "invalid_breakdown_score", f"Round {position} has scores outside the rubric limits."))
        for field in ("largest_mismatches", "prompt_delta"):
            value = round_data.get(field)
            if not isinstance(value, list) or not value or not all(isinstance(item, str) and item.strip() for item in value):
                issues.append(issue("warning", "missing_evidence", f"Round {position} needs non-empty '{field}' evidence."))
        for field in ("parameter_delta", "control_delta"):
            if not isinstance(round_data.get(field), dict):
                issues.append(issue("warning", "invalid_delta", f"Round {position} '{field}' should be an object."))
    if isinstance(session.get("max_rounds"), int) and len(rounds) > session["max_rounds"]:
        issues.append(issue("error", "round_limit_exceeded", "Session contains more rounds than max_rounds."))
    if rounds and all(isinstance(item, dict) and isinstance(item.get("score"), int) for item in rounds):
        expected_best = max(rounds, key=lambda item: (item["score"], -item["round"]))
        if session.get("best") != expected_best:
            issues.append(issue("error", "best_mismatch", "Stored best candidate does not match the deterministic best round."))
        required_stop_keys = {"target_score", "max_rounds", "min_best_improvement"}
        if required_stop_keys.issubset(session):
            expected_stop = evaluate_stop(session)
            if session.get("stop") != expected_stop:
                issues.append(issue("error", "stop_mismatch", "Stored stop decision does not match deterministic stop rules."))
    return issues


def init_session(args: argparse.Namespace) -> int:
    if args.session.exists() and not args.force:
        raise FileExistsError(f"Session exists: {args.session}. Use --force to replace it.")
    if args.target_score < 0 or args.target_score > 100:
        raise ValueError("--target-score must be 0 to 100.")
    if args.max_rounds < 1 or args.min_best_improvement < 0:
        raise ValueError("Round and improvement limits must be non-negative (rounds at least 1).")
    session = {
        "schema_version": 1,
        "reference": args.reference,
        "target": args.target,
        "target_score": args.target_score,
        "max_rounds": args.max_rounds,
        "min_best_improvement": args.min_best_improvement,
        "created_at": now(),
        "updated_at": now(),
        "rounds": [],
        "best": None,
        "stop": {"should_stop": False, "reason": "continue"},
    }
    write_object(args.session, session)
    print(json.dumps(session, ensure_ascii=False, indent=2))
    return 0


def add_round(args: argparse.Namespace) -> int:
    session = read_object(args.session)
    required = {"rounds", "target_score", "max_rounds", "min_best_improvement"}
    if not required.issubset(session):
        raise ValueError("Not a valid Img2Prompt reconstruction session.")
    if session.get("stop", {}).get("should_stop") and not args.allow_after_stop:
        raise RuntimeError("Session has already stopped. Start a new session or pass --allow-after-stop deliberately.")
    existing_issues = audit_session(session)
    errors = [item for item in existing_issues if item["severity"] == "error"]
    if errors:
        raise ValueError("Session audit failed before adding a round: " + "; ".join(item["code"] for item in errors))
    round_data = validate_round(read_object(args.round_file), len(session["rounds"]) + 1)
    if any(item.get("candidate") == round_data["candidate"] for item in session["rounds"]):
        raise ValueError(f"Candidate already exists in this session: {round_data['candidate']}")
    session["rounds"].append(round_data)
    refresh(session)
    write_object(args.session, session)
    print(json.dumps({"added": round_data, "best": session["best"], "stop": session["stop"]}, ensure_ascii=False, indent=2))
    return 0


def audit_command(args: argparse.Namespace) -> int:
    session = read_object(args.session)
    issues = audit_session(session)
    errors = [item for item in issues if item["severity"] == "error"]
    print(json.dumps({"session": str(args.session), "valid": not errors, "issues": issues}, ensure_ascii=False, indent=2))
    return 0 if not errors else 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    init = subcommands.add_parser("init")
    init.add_argument("--session", type=Path, required=True)
    init.add_argument("--reference", required=True)
    init.add_argument("--target", required=True)
    init.add_argument("--target-score", type=int, default=60)
    init.add_argument("--max-rounds", type=int, default=5)
    init.add_argument("--min-best-improvement", type=int, default=5)
    init.add_argument("--force", action="store_true")
    add = subcommands.add_parser("add")
    add.add_argument("--session", type=Path, required=True)
    add.add_argument("--round-file", type=Path, required=True)
    add.add_argument("--allow-after-stop", action="store_true")
    audit = subcommands.add_parser("audit")
    audit.add_argument("--session", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "init":
        return init_session(args)
    if args.command == "add":
        return add_round(args)
    return audit_command(args)


if __name__ == "__main__":
    raise SystemExit(main())
