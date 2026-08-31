#!/usr/bin/env python3
"""Compile a reconstruction spec into one model-family prompt package.

This script does not analyze images. It makes a human/agent-created reconstruction
spec reproducible across prompt dialects without pretending every model supports
the same syntax.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


TARGET_PROFILES = {
    "generic-online": "natural",
    "image2": "natural",
    "gpt-image-2": "natural",
    "banana2": "natural",
    "nano-banana-2": "natural",
    "grok": "natural",
    "grok-imagine": "natural",
    "flux": "natural",
    "gpt-image": "natural",
    "novelai": "novelai-tags",
    "novelai-v4": "novelai-tags",
    "sdxl": "weighted-tags",
    "sd-forge": "weighted-tags",
    "a1111": "weighted-tags",
    "comfyui": "weighted-tags",
}

VALID_MODES = {"t2i", "img2img", "edit", "inpaint"}
I2I_ONLY_CONTROLS = ("reference_strength", "denoise", "structural_control", "mask", "mask_path")
KNOWN_CONTROLS = {
    "aspect_ratio",
    "image_size",
    "resolution",
    "width",
    "height",
    "seed",
    "reference_strength",
    "denoise",
    "structural_control",
    "mask",
    "mask_path",
    "steps",
    "cfg",
    "sampler",
    "scheduler",
    "checkpoint",
    "vae",
    "lora",
}


def read_spec(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("Reconstruction spec must be a JSON object.")
    return value


def strings(value: Any, field: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError(f"'{field}' must be an array of strings.")
    return [item.strip() for item in value if item.strip()]


def choose_profile(spec: dict[str, Any], override: str | None) -> str:
    if override:
        return override
    target = str(spec.get("target", "generic-online")).casefold()
    return TARGET_PROFILES.get(target, "natural")


def read_adapter(path: Path) -> dict[str, Any]:
    adapter = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(adapter, dict):
        raise ValueError("Adapter must be a JSON object.")
    name = adapter.get("name")
    profile = adapter.get("profile")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Adapter needs a non-empty 'name'.")
    if profile not in {"natural", "tags", "weighted-tags", "novelai-tags"}:
        raise ValueError("Adapter 'profile' must be natural, tags, weighted-tags, or novelai-tags.")
    normalized = {"name": name.strip(), "profile": profile}
    for key in ["supports_negative_prompt", "supports_weights", "supports_reference_image", "supports_seed", "supports_mask"]:
        value = adapter.get(key, False)
        if not isinstance(value, bool):
            raise ValueError(f"Adapter '{key}' must be true or false.")
        normalized[key] = value
    normalized["notes"] = adapter.get("notes", "")
    raw_modes = adapter.get("supported_modes")
    if raw_modes is not None:
        if not isinstance(raw_modes, list) or not raw_modes or not all(isinstance(item, str) and item in VALID_MODES for item in raw_modes):
            raise ValueError("Adapter 'supported_modes' must be a non-empty array using only t2i, img2img, edit, or inpaint.")
        normalized["supported_modes"] = sorted(set(raw_modes))
    else:
        normalized["supported_modes"] = None
    raw_controls = adapter.get("supported_controls")
    if raw_controls is not None:
        if not isinstance(raw_controls, list) or not all(isinstance(item, str) and item in KNOWN_CONTROLS for item in raw_controls):
            raise ValueError("Adapter 'supported_controls' must be an array of known control names.")
        supported_controls = sorted(set(raw_controls))
        if "seed" in supported_controls and not normalized["supports_seed"]:
            raise ValueError("Adapter supports_control 'seed' requires supports_seed=true.")
        if any(item in supported_controls for item in {"reference_strength", "denoise", "structural_control"}) and not normalized["supports_reference_image"]:
            raise ValueError("Reference-related supported_controls require supports_reference_image=true.")
        if any(item in supported_controls for item in {"mask", "mask_path"}) and not normalized["supports_mask"]:
            raise ValueError("Mask supported_controls require supports_mask=true.")
        normalized["supported_controls"] = supported_controls
    else:
        normalized["supported_controls"] = None
    if normalized["profile"] in {"weighted-tags", "novelai-tags"} and not normalized["supports_weights"]:
        raise ValueError("A weighted tag adapter must set supports_weights to true.")
    return normalized


def dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for item in items:
        key = item.casefold()
        if key not in seen:
            output.append(item)
            seen.add(key)
    return output


def normalize_tag_term(value: str) -> str:
    return " ".join(value.casefold().replace("_", " ").replace("-", " ").split())


def parse_emphasis(spec: dict[str, Any]) -> list[tuple[str, float]]:
    values = spec.get("emphasis", [])
    if not isinstance(values, list):
        raise ValueError("'emphasis' must be an array.")
    parsed: list[tuple[str, float]] = []
    for value in values:
        if not isinstance(value, dict) or not isinstance(value.get("text"), str):
            raise ValueError("Each emphasis item needs a string 'text'.")
        weight = value.get("weight", 1.1)
        if not isinstance(weight, (int, float)) or not 0.1 <= float(weight) <= 2.0:
            raise ValueError("Emphasis weights must be numeric and between 0.1 and 2.0.")
        parsed.append((value["text"].strip(), float(weight)))
    if len(parsed) > 3:
        raise ValueError("Use at most three emphasis items to avoid prompt inflation.")
    return [(text, weight) for text, weight in parsed if text]


def parse_tag_coverage(spec: dict[str, Any], must_match: list[str], available_tags: list[str]) -> tuple[dict[str, list[str]], list[str]]:
    raw = spec.get("tag_coverage", {})
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError("'tag_coverage' must be an object when supplied.")
    coverage: dict[str, list[str]] = {}
    warnings: list[str] = []
    available = {normalize_tag_term(term) for term in available_tags}
    for anchor in must_match:
        mapped = raw.get(anchor)
        if not isinstance(mapped, list) or not all(isinstance(item, str) and item.strip() for item in mapped):
            warnings.append(f"must_match_not_tag_covered: '{anchor}' has no tag_coverage entry.")
            continue
        values = [item.strip() for item in mapped]
        coverage[anchor] = values
        for term in values:
            if normalize_tag_term(term) not in available:
                warnings.append(f"tag_coverage_term_missing: '{term}' for '{anchor}' is not in tag_terms.")
    return coverage, warnings


def parse_tag_blocks(spec: dict[str, Any]) -> dict[str, list[str]]:
    raw = spec.get("tag_blocks", {})
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError("'tag_blocks' must be an object when supplied.")
    allowed = ["layout", "subject", "scene_light", "medium", "style_optional"]
    unknown = set(raw) - set(allowed)
    if unknown:
        raise ValueError(f"Unknown tag_blocks keys: {', '.join(sorted(unknown))}.")
    return {key: dedupe(strings(raw.get(key), f"tag_blocks.{key}")) for key in allowed}


def adapt_controls(controls: dict[str, Any], mode: str, adapter: dict[str, Any] | None) -> tuple[dict[str, Any], list[dict[str, Any]], list[str]]:
    if mode not in VALID_MODES:
        raise ValueError(f"Unsupported mode: {mode}. Expected one of {', '.join(sorted(VALID_MODES))}.")
    # Null is the reconstruction-spec representation for an intentionally
    # unset control. Never emit it as if it were a provider/UI parameter.
    supported = {key: value for key, value in controls.items() if value is not None}
    unsupported: list[dict[str, Any]] = []
    warnings: list[str] = []
    if mode == "t2i":
        for key in I2I_ONLY_CONTROLS:
            if key in supported and supported[key] is not None:
                value = supported.pop(key)
                unsupported.append({"key": key, "value": value, "reason": "mode_t2i_disallows_image_control"})
                warnings.append(f"mode_incompatible_control: '{key}' was removed because t2i has no reference-image input.")
    if adapter is None:
        if mode == "inpaint" and not any(supported.get(key) for key in ["mask", "mask_path"]):
            warnings.append("inpaint_without_mask: selected mode needs a mask or mask_path.")
        return supported, unsupported, warnings
    supported_modes = adapter.get("supported_modes")
    if supported_modes is not None and mode not in supported_modes:
        for key in list(supported):
            if supported[key] is not None:
                unsupported.append({"key": key, "value": supported.pop(key), "reason": "adapter_mode_not_supported"})
        warnings.append(f"unsupported_mode: '{mode}' is not declared in adapter supported_modes.")
        return supported, unsupported, warnings
    declared_controls = adapter.get("supported_controls")
    if declared_controls is not None:
        declared = set(declared_controls)
        for key in list(supported):
            if key in KNOWN_CONTROLS and supported[key] is not None and key not in declared:
                unsupported.append({"key": key, "value": supported.pop(key), "reason": "adapter_control_not_declared"})
                warnings.append(f"unsupported_control: '{key}' was removed because adapter does not declare it in supported_controls.")
    rules = {
        "seed": "supports_seed",
        "reference_strength": "supports_reference_image",
        "denoise": "supports_reference_image",
        "structural_control": "supports_reference_image",
        "mask": "supports_mask",
        "mask_path": "supports_mask",
    }
    for key, capability in rules.items():
        if key in supported and supported[key] is not None and not adapter[capability]:
            value = supported.pop(key)
            unsupported.append({"key": key, "value": value, "reason": f"adapter_{capability}_false"})
            warnings.append(f"unsupported_control: '{key}' was removed because adapter {capability} is false.")
    if mode == "inpaint":
        if not adapter["supports_mask"]:
            warnings.append("inpaint_without_mask_support: selected adapter cannot perform masked inpainting.")
        elif not any(supported.get(key) for key in ["mask", "mask_path"]):
            warnings.append("inpaint_without_mask: selected mode needs a mask or mask_path.")
    return supported, unsupported, warnings


def compile_spec(spec: dict[str, Any], profile: str, supports_negative_prompt: bool = True, adapter: dict[str, Any] | None = None) -> dict[str, Any]:
    blocks = [
        strings(spec.get("anchor_layout"), "anchor_layout"),
        strings(spec.get("anchor_subject"), "anchor_subject"),
        strings(spec.get("scene_light"), "scene_light"),
        strings(spec.get("medium"), "medium"),
        strings(spec.get("style_optional"), "style_optional"),
    ]
    terms = dedupe([term for block in blocks for term in block])
    if not terms:
        raise ValueError("At least one visible reconstruction term is required.")
    negative = dedupe(strings(spec.get("negative"), "negative"))
    tag_terms = dedupe(strings(spec.get("tag_terms"), "tag_terms"))
    negative_tag_terms = dedupe(strings(spec.get("negative_tag_terms"), "negative_tag_terms"))
    tag_blocks = parse_tag_blocks(spec)
    block_tag_terms = dedupe([term for key in tag_blocks for term in tag_blocks[key]])
    if block_tag_terms:
        tag_terms = block_tag_terms
    emphasis = parse_emphasis(spec)
    must_match = strings(spec.get("must_match"), "must_match")
    warnings: list[str] = []
    natural_core = ". ".join(
        ", ".join(block) for block in blocks[:3] if block
    ) + "."
    natural_full = ". ".join(
        ", ".join(block) for block in blocks if block
    ) + "."
    tag_core_terms = dedupe([*tag_blocks["layout"], *tag_blocks["subject"], *tag_blocks["scene_light"]])
    tag_full_terms = dedupe([*tag_core_terms, *tag_blocks["medium"], *tag_blocks["style_optional"]])
    if profile == "natural":
        if emphasis:
            warnings.append("emphasis_ignored: natural prompt dialect has no portable weight syntax; encode priority through wording/order instead.")
        positive = natural_full
        core_positive = natural_core
        negative_prompt = "; ".join(negative) if supports_negative_prompt else None
        exclusions = [] if supports_negative_prompt else negative
    elif profile == "tags":
        if emphasis:
            warnings.append("emphasis_ignored: tags profile does not emit weighted syntax; use weighted-tags only with a confirmed compatible adapter.")
        if not tag_terms:
            warnings.append("tag_terms_missing: emitted visible prose as a fallback; verify every term against the tag catalog before use.")
        if not tag_blocks or not any(tag_blocks.values()):
            warnings.append("tag_blocks_missing: core prompt equals full tag prompt; style ablation is unavailable.")
        core_positive = ", ".join(tag_core_terms or tag_terms or terms)
        positive = ", ".join(tag_full_terms or tag_terms or terms)
        tag_negative = negative_tag_terms or negative
        if negative and not negative_tag_terms:
            warnings.append("negative_tag_terms_missing: negative prose was used as a fallback.")
        negative_prompt = ", ".join(tag_negative) if supports_negative_prompt else None
        exclusions = [] if supports_negative_prompt else tag_negative
        tag_coverage, coverage_warnings = parse_tag_coverage(spec, must_match, tag_terms)
        warnings.extend(coverage_warnings)
    elif profile == "weighted-tags":
        if not tag_terms:
            warnings.append("tag_terms_missing: emitted visible prose as a fallback; verify every term against the tag catalog before use.")
        weighted = [f"({text}:{weight:.2f})" for text, weight in emphasis]
        if tag_terms:
            available = {normalize_tag_term(term) for term in tag_terms}
            for text, _ in emphasis:
                if normalize_tag_term(text) not in available:
                    warnings.append(f"emphasis_not_in_tag_terms: '{text}' is not among the verified tag_terms.")
        if not tag_blocks or not any(tag_blocks.values()):
            warnings.append("tag_blocks_missing: core prompt equals full tag prompt; style ablation is unavailable.")
        core_positive = ", ".join(tag_core_terms or tag_terms or terms)
        positive = ", ".join(dedupe([*(tag_full_terms or tag_terms or terms), *weighted]))
        tag_negative = negative_tag_terms or negative
        if negative and not negative_tag_terms:
            warnings.append("negative_tag_terms_missing: negative prose was used as a fallback.")
        negative_prompt = ", ".join(tag_negative) if supports_negative_prompt else None
        exclusions = [] if supports_negative_prompt else tag_negative
        tag_coverage, coverage_warnings = parse_tag_coverage(spec, must_match, tag_terms)
        warnings.extend(coverage_warnings)
    elif profile == "novelai-tags":
        if not tag_terms:
            warnings.append("tag_terms_missing: emitted visible prose as a fallback; verify every term against the tag catalog before use.")
        if not tag_blocks or not any(tag_blocks.values()):
            warnings.append("tag_blocks_missing: core prompt equals full tag prompt; style ablation is unavailable.")
        available = {normalize_tag_term(term) for term in tag_terms}
        weight_by_term: dict[str, tuple[str, float]] = {}
        for text, weight in emphasis:
            normalized_text = normalize_tag_term(text)
            if normalized_text not in available:
                warnings.append(f"emphasis_not_in_tag_terms: '{text}' is not among the verified tag_terms.")
                continue
            weight_by_term[normalized_text] = (text, weight)
        core_positive = ", ".join(tag_core_terms or tag_terms or terms)
        full_terms = tag_full_terms or tag_terms or terms
        positive = ", ".join(
            f"{weight_by_term[normalize_tag_term(term)][1]:.2f}::{term}::"
            if normalize_tag_term(term) in weight_by_term
            else term
            for term in full_terms
        )
        tag_negative = negative_tag_terms or negative
        if negative and not negative_tag_terms:
            warnings.append("negative_tag_terms_missing: negative prose was used as a fallback.")
        negative_prompt = ", ".join(tag_negative) if supports_negative_prompt else None
        exclusions = [] if supports_negative_prompt else tag_negative
        tag_coverage, coverage_warnings = parse_tag_coverage(spec, must_match, tag_terms)
        warnings.extend(coverage_warnings)
    else:
        raise ValueError(f"Unsupported profile: {profile}")

    controls = spec.get("controls", {})
    if not isinstance(controls, dict):
        raise ValueError("'controls' must be an object when supplied.")
    mode = str(spec.get("mode", "t2i"))
    controls, unsupported_controls, control_warnings = adapt_controls(controls, mode, adapter)
    warnings.extend(control_warnings)
    if profile == "natural":
        tag_coverage = {}
    return {
        "target": spec.get("target", "generic-online"),
        "profile": profile,
        "mode": mode,
        "positive_prompt": positive,
        "positive_prompt_core": core_positive,
        "positive_prompt_full": positive,
        "negative_prompt": negative_prompt,
        "excluded_concepts": exclusions,
        "controls": controls,
        "unsupported_controls": unsupported_controls,
        "must_match": must_match,
        "tag_coverage": tag_coverage,
        "uncertainties": strings(spec.get("uncertainties"), "uncertainties"),
        "adapter": adapter,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--profile", choices=["natural", "tags", "weighted-tags", "novelai-tags"])
    parser.add_argument("--adapter", type=Path, help="Model capability adapter JSON.")
    parser.add_argument("--output", type=Path, help="Write package JSON instead of stdout.")
    args = parser.parse_args()
    spec = read_spec(args.spec)
    if args.adapter and args.profile:
        parser.error("Use either --adapter or --profile, not both.")
    adapter = read_adapter(args.adapter) if args.adapter else None
    profile = adapter["profile"] if adapter else choose_profile(spec, args.profile)
    package = compile_spec(
        spec,
        profile,
        supports_negative_prompt=adapter["supports_negative_prompt"] if adapter else profile != "natural",
        adapter=adapter,
    )
    text = json.dumps(package, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
