#!/usr/bin/env python3
"""Validate the v0 skill skeleton and derived catalog indexes."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from _data_root import resolve_v0_root

V0_ROOT = resolve_v0_root("img2prompt", "catalogs")
SKILL_ROOT = V0_ROOT / "img2prompt"
CATALOGS = V0_ROOT / "catalogs"


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def main() -> int:
    skill = SKILL_ROOT / "SKILL.md"
    if not skill.exists():
        fail("SKILL.md is missing")
    text = skill.read_text(encoding="utf-8")
    if not text.startswith("---\nname: img2prompt\n") or "\ndescription:" not in text:
        fail("SKILL.md frontmatter is invalid")

    required_references = [
        "task-routing.md",
        "image-analysis.md",
        "subject-routing.md",
        "reconstruction-spec.md",
        "model-routing.md",
        "adapter-capabilities.md",
        "model-adapter-schema.md",
        "auto-reconstruction-loop.md",
        "evaluation-rubric.md",
        "i2i-control-strategy.md",
        "iteration-session-schema.md",
        "iteration-diagnosis.md",
        "prompt-compiler.md",
        "prompt-layering.md",
        "spec-lint.md",
        "prepare-reconstruction.md",
        "reconstruction-schema.md",
        "comfyui-adapter.md",
        "data-access.md",
        "artist-style.md",
        "catalogs/tags.md",
        "tag-proposals.md",
        "catalogs/artists.md",
        "catalogs/style-recipes.md",
        "models/online.md",
        "models/local.md",
    ]
    for relative in required_references:
        if not (SKILL_ROOT / "references" / relative).exists():
            fail(f"reference missing: {relative}")

    for relative in [
        "scripts/search_catalog.py",
        "scripts/suggest_tags.py",
        "scripts/propose_tags_from_spec.py",
        "scripts/_data_root.py",
        "scripts/run_comfyui_workflow.py",
        "scripts/convert_comfyui_canvas.py",
        "scripts/inspect_comfyui_workflow.py",
        "scripts/compile_prompt.py",
        "scripts/update_reconstruction_session.py",
        "scripts/diagnose_iteration.py",
        "scripts/lint_reconstruction_spec.py",
        "scripts/prepare_reconstruction.py",
        "scripts/resolve_artist_terms.py",
        "scripts/fetch_gelbooru_tags.py",
        "scripts/fetch_google_sheet.py",
        "scripts/import_dressing_doll_tags.py",
        "scripts/validate_catalogs.py",
        "assets/comfyui-mapping.example.json",
        "assets/reconstruction-spec.example.json",
        "assets/iteration-round.example.json",
        "assets/model-adapter-hosted.example.json",
        "assets/model-adapter-local.example.json",
        "assets/model-adapter-gpt-image-2.example.json",
        "assets/model-adapter-nano-banana-2.example.json",
        "assets/model-adapter-grok-imagine.example.json",
        "assets/model-adapter-novelai-v4.example.json",
    ]:
        if not (SKILL_ROOT / relative).exists():
            fail(f"skill resource missing: {relative}")

    forbidden_sensitive_paths = [
        SKILL_ROOT / ".env",
        SKILL_ROOT / "secrets",
        SKILL_ROOT / "credentials",
    ]
    forbidden_sensitive_paths.extend(SKILL_ROOT.glob(".env.*"))
    for path in forbidden_sensitive_paths:
        if path.exists():
            fail(f"sensitive local configuration must not be packaged: {path.name}")

    if "../../catalogs/" in text or "../../sources/" in text:
        fail("SKILL.md contains a catalog/source path that escapes v0")

    for relative in [
        "manifests/sources.json",
        "indexes/tags-index.json",
        "indexes/artists-index.json",
        "indexes/style-recipes-index.json",
        "tags/tag-supermarket.jsonl",
        "artists/shards",
        "tags/dressing-doll/terms.jsonl",
        "tags/dressing-doll/import-manifest.json",
    ]:
        if not (CATALOGS / relative).exists():
            fail(f"catalog output missing: {relative}")

    sources = json.loads((CATALOGS / "manifests" / "sources.json").read_text(encoding="utf-8"))
    if sources["sources"]["danbooru_diffusion_prompt_builder"]["status"] != "imported":
        fail("tag-supermarket source is not marked imported")
    if sources["sources"]["artist_generator"]["status"] != "imported_reference_only":
        fail("artist index source state is unexpected")
    if sources["sources"].get("dressing_doll_tags", {}).get("status") != "imported_reference_only":
        fail("Dressing-doll source state is unexpected")

    tags_index = json.loads((CATALOGS / "indexes" / "tags-index.json").read_text(encoding="utf-8"))
    artists_index = json.loads((CATALOGS / "indexes" / "artists-index.json").read_text(encoding="utf-8"))
    if tags_index["records"] <= 0:
        fail("tag catalog has no records")
    if artists_index["records"] <= 0 or not artists_index["shards"]:
        fail("artist catalog has no records or shards")
    print(
        f"OK: {tags_index['records']} tag records, "
        f"{artists_index['records']} artist records, "
        f"{len(artists_index['shards'])} artist shards"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
