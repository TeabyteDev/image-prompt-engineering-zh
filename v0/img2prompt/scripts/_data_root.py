"""Resolve the v0 data root for workspace and globally installed skill copies."""

from __future__ import annotations

import os
from pathlib import Path


def resolve_v0_root(*required: str) -> Path:
    script_dir = Path(__file__).resolve().parent
    skill_root = script_dir.parent
    candidates: list[Path] = []
    configured = os.getenv("IMG2PROMPT_DATA_ROOT")
    if configured:
        candidates.append(Path(configured).expanduser())
    candidates.append(skill_root.parent)
    candidates.extend(parent / "v0" for parent in [Path.cwd(), *Path.cwd().parents])
    for candidate in candidates:
        candidate = candidate.resolve()
        if all((candidate / name).exists() for name in required):
            return candidate
    need = ", ".join(required) if required else "v0 data"
    raise FileNotFoundError(
        f"Could not locate {need}. Set IMG2PROMPT_DATA_ROOT to the absolute v0 directory when using an installed skill copy."
    )
