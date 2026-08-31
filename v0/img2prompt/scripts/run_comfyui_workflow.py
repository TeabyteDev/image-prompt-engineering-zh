#!/usr/bin/env python3
"""Submit a verified ComfyUI API workflow with an explicit input mapping.

Always run with --dry-run first. The script does not start ComfyUI, convert a
canvas workflow, or infer node IDs.
"""

from __future__ import annotations

import argparse
import copy
import json
import mimetypes
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def set_mapped_input(workflow: dict[str, Any], mapping: dict[str, Any], key: str, value: Any) -> dict[str, Any] | None:
    if value is None:
        return None
    target = mapping.get(key)
    if not isinstance(target, dict):
        raise ValueError(f"Mapping has no object for '{key}'.")
    node_id = str(target.get("node_id", ""))
    input_name = target.get("input")
    if not node_id or not isinstance(input_name, str) or not input_name:
        raise ValueError(f"Mapping for '{key}' needs non-empty node_id and input.")
    node = workflow.get(node_id)
    if not isinstance(node, dict) or not isinstance(node.get("inputs"), dict):
        raise ValueError(f"Mapped node '{node_id}' for '{key}' is not an API workflow node with inputs.")
    node["inputs"][input_name] = value
    return {"key": key, "node_id": node_id, "input": input_name, "value": value}


def post_json(url: str, payload: dict[str, Any]) -> dict[str, Any]:
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=45) as response:  # nosec B310: user-selected local ComfyUI endpoint
        value = json.loads(response.read().decode("utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError("ComfyUI returned a non-object response to /prompt.")
    return value


def get_json(url: str) -> dict[str, Any]:
    with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=45) as response:  # nosec B310: user-selected local ComfyUI endpoint
        value = json.loads(response.read().decode("utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError("ComfyUI returned a non-object history response.")
    return value


def parse_mapped_value(raw_value: str) -> Any:
    """Parse JSON scalars/containers while retaining ordinary text unchanged."""
    try:
        return json.loads(raw_value)
    except json.JSONDecodeError:
        return raw_value


def parse_set_arguments(values: list[str]) -> list[tuple[str, Any]]:
    parsed: list[tuple[str, Any]] = []
    for value in values:
        key, separator, raw_value = value.partition("=")
        key = key.strip()
        if not separator or not key:
            raise ValueError("Each --set value must use KEY=VALUE, for example --set denoise=0.45.")
        parsed.append((key, parse_mapped_value(raw_value)))
    return parsed


def parse_seeds(raw_value: str) -> list[int]:
    """Parse a small explicit seed exploration list without implicit randomization."""
    values = [item.strip() for item in raw_value.split(",") if item.strip()]
    if not values:
        raise ValueError("--seeds needs one or more comma-separated integer seeds.")
    try:
        seeds = [int(item) for item in values]
    except ValueError as error:
        raise ValueError("--seeds must contain comma-separated integers.") from error
    if len(set(seeds)) != len(seeds):
        raise ValueError("--seeds must not contain duplicates.")
    if len(seeds) > 8:
        raise ValueError("--seeds accepts at most 8 seeds; keep exploration batches small and deliberate.")
    return seeds


def multipart_upload_body(field_name: str, source: Path, upload_name: str, boundary: str) -> bytes:
    """Create the small multipart body accepted by ComfyUI's /upload/image endpoint."""
    mime_type = mimetypes.guess_type(source.name)[0] or "application/octet-stream"
    lines = [
        f"--{boundary}\r\n".encode("utf-8"),
        f'Content-Disposition: form-data; name="{field_name}"; filename="{upload_name}"\r\n'.encode("utf-8"),
        f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8"),
        source.read_bytes(),
        b"\r\n",
        f"--{boundary}\r\n".encode("utf-8"),
        b'Content-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n',
        f"--{boundary}--\r\n".encode("utf-8"),
    ]
    return b"".join(lines)


def upload_image(host: str, source: Path, label: str) -> dict[str, str]:
    """Upload an explicitly supplied local image to ComfyUI's input directory."""
    if not source.is_file():
        raise FileNotFoundError(f"{label} image does not exist or is not a file: {source}")
    safe_stem = "".join(character if character.isalnum() or character in "-_" else "_" for character in source.stem)
    upload_name = f"img2prompt_{label}_{uuid.uuid4().hex[:12]}_{safe_stem}{source.suffix.lower()}"
    boundary = f"----img2prompt{uuid.uuid4().hex}"
    request = Request(
        f"{host}/upload/image",
        data=multipart_upload_body("image", source, upload_name, boundary),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "Accept": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=60) as response:  # nosec B310: user-selected local ComfyUI endpoint
        response_value = json.loads(response.read().decode("utf-8"))
    if not isinstance(response_value, dict):
        raise RuntimeError(f"ComfyUI returned an invalid image-upload response for {label}: {response_value!r}")
    name = response_value.get("name")
    if not isinstance(name, str) or not name:
        raise RuntimeError(f"ComfyUI image upload for {label} did not return a file name: {response_value}")
    subfolder = response_value.get("subfolder")
    mapped_name = f"{subfolder}/{name}" if isinstance(subfolder, str) and subfolder else name
    return {"label": label, "source": str(source), "name": mapped_name}


def collect_images(history: dict[str, Any], prompt_id: str) -> list[dict[str, Any]]:
    entry = history.get(prompt_id, history)
    if not isinstance(entry, dict):
        return []
    outputs = entry.get("outputs", {})
    images: list[dict[str, Any]] = []
    if not isinstance(outputs, dict):
        return images
    for output in outputs.values():
        if not isinstance(output, dict):
            continue
        for image in output.get("images", []):
            if isinstance(image, dict) and image.get("filename"):
                images.append(image)
    return images


def download_images(host: str, images: list[dict[str, Any]], destination: Path) -> list[str]:
    destination.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    for image in images:
        query = urlencode({key: image[key] for key in ("filename", "subfolder", "type") if image.get(key) is not None})
        with urlopen(Request(f"{host}/view?{query}"), timeout=60) as response:  # nosec B310: user-selected local ComfyUI endpoint
            content = response.read()
        filename = Path(str(image["filename"])).name
        target = destination / filename
        target.write_bytes(content)
        saved.append(str(target))
    return saved


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workflow-api", type=Path, required=True, help="ComfyUI API-format workflow JSON.")
    parser.add_argument("--mapping", type=Path, required=True, help="Prompt/control mapping JSON.")
    parser.add_argument("--positive", required=True)
    parser.add_argument("--negative")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--seeds", help="Small comma-separated seed exploration batch; mutually exclusive with --seed.")
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--reference-image", type=Path, help="Reference image to upload and set through mapping key reference_image.")
    parser.add_argument("--mask-image", type=Path, help="Mask image to upload and set through mapping key mask_image.")
    parser.add_argument("--denoise", type=float)
    parser.add_argument("--steps", type=int)
    parser.add_argument("--cfg", type=float)
    parser.add_argument("--sampler")
    parser.add_argument("--scheduler")
    parser.add_argument(
        "--set",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Set any additional explicitly mapped workflow input. VALUE may be a JSON scalar, array, or object.",
    )
    parser.add_argument("--host", default="http://127.0.0.1:8188")
    parser.add_argument("--output-dir", type=Path, default=Path("comfyui-output"))
    parser.add_argument("--timeout", type=float, default=600)
    parser.add_argument("--poll", type=float, default=1)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.seed is not None and args.seeds:
        parser.error("Use either --seed or --seeds, not both.")
    try:
        seed_values = parse_seeds(args.seeds) if args.seeds else [args.seed]
    except ValueError as error:
        parser.error(str(error))

    host = args.host.rstrip("/")
    workflow = copy.deepcopy(load_json(args.workflow_api))
    mapping = load_json(args.mapping)
    changes: list[dict[str, Any]] = []
    uploads: list[dict[str, str]] = []
    for key, value in [
        ("positive_prompt", args.positive),
        ("negative_prompt", args.negative),
        ("width", args.width),
        ("height", args.height),
        ("denoise", args.denoise),
        ("steps", args.steps),
        ("cfg", args.cfg),
        ("sampler", args.sampler),
        ("scheduler", args.scheduler),
    ]:
        change = set_mapped_input(workflow, mapping, key, value)
        if change:
            changes.append(change)

    for key, value in parse_set_arguments(args.set):
        change = set_mapped_input(workflow, mapping, key, value)
        if change:
            changes.append(change)

    image_arguments = [("reference_image", args.reference_image), ("mask_image", args.mask_image)]
    for key, source in image_arguments:
        if source is not None and not isinstance(mapping.get(key), dict):
            raise ValueError(f"Mapping has no object for '{key}'.")
    if args.dry_run:
        runs: list[dict[str, Any]] = []
        for seed in seed_values:
            candidate_workflow = copy.deepcopy(workflow)
            candidate_changes = list(changes)
            seed_change = set_mapped_input(candidate_workflow, mapping, "seed", seed)
            if seed_change:
                candidate_changes.append(seed_change)
            runs.append({"seed": seed, "changes": candidate_changes})
        for key, source in image_arguments:
            if source is not None:
                if not source.is_file():
                    raise FileNotFoundError(f"{key} does not exist or is not a file: {source}")
                target = mapping[key]
                upload_change = {"key": key, "upload": str(source), "mapped_node_id": str(target.get("node_id", "")), "mapped_input": target.get("input")}
                for run in runs:
                    run["changes"].append(upload_change)

    if args.dry_run:
        print(json.dumps({"dry_run": True, "host": host, "runs": runs}, ensure_ascii=False, indent=2))
        return 0

    for key, source in image_arguments:
        if source is None:
            continue
        uploaded = upload_image(host, source, key)
        change = set_mapped_input(workflow, mapping, key, uploaded["name"])
        if change:
            changes.append(change)
            uploads.append(uploaded)

    manifests: list[dict[str, Any]] = []
    for seed in seed_values:
        candidate_workflow = copy.deepcopy(workflow)
        candidate_changes = list(changes)
        seed_change = set_mapped_input(candidate_workflow, mapping, "seed", seed)
        if seed_change:
            candidate_changes.append(seed_change)
        response = post_json(f"{host}/prompt", {"prompt": candidate_workflow, "client_id": str(uuid.uuid4())})
        prompt_id = response.get("prompt_id")
        if not isinstance(prompt_id, str) or not prompt_id:
            raise RuntimeError(f"ComfyUI did not return prompt_id: {response}")

        deadline = time.monotonic() + args.timeout
        history: dict[str, Any] = {}
        while time.monotonic() < deadline:
            history = get_json(f"{host}/history/{prompt_id}")
            images = collect_images(history, prompt_id)
            if images:
                saved = download_images(host, images, args.output_dir)
                manifest = {
                    "prompt_id": prompt_id,
                    "host": host,
                    "seed": seed,
                    "completed_at": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
                    "changes": candidate_changes,
                    "uploads": uploads,
                    "saved_images": saved,
                }
                (args.output_dir / f"{prompt_id}-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                manifests.append(manifest)
                break
            time.sleep(max(args.poll, 0.1))
        else:
            raise TimeoutError(f"ComfyUI did not return images within {args.timeout} seconds for prompt_id={prompt_id}.")
    if len(manifests) == 1:
        print(json.dumps(manifests[0], ensure_ascii=False, indent=2))
        return 0
    batch_manifest = {
        "batch_id": str(uuid.uuid4()),
        "host": host,
        "seeds": seed_values,
        "completed_at": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "runs": manifests,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / f"{batch_manifest['batch_id']}-batch-manifest.json").write_text(json.dumps(batch_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(batch_manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
