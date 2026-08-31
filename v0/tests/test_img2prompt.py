"""Regression tests for the deterministic Img2Prompt helpers."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


V0 = Path(__file__).resolve().parents[1]
SCRIPTS = V0 / "img2prompt" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import build_catalogs  # noqa: E402
from compile_prompt import compile_spec, read_adapter  # noqa: E402
from diagnose_iteration import diagnose  # noqa: E402
from fetch_gelbooru_tags import resume_state, write_manifest  # noqa: E402
from import_dressing_doll_tags import collect, normalize_tag  # noqa: E402
from inspect_comfyui_workflow import build_mapping, inspect, parse_map_argument  # noqa: E402
from lint_reconstruction_spec import lint  # noqa: E402
from propose_tags_from_spec import best_candidate, collect_queries  # noqa: E402
from resolve_artist_terms import resolve  # noqa: E402
from run_comfyui_workflow import (  # noqa: E402
    multipart_upload_body,
    parse_seeds,
    parse_set_arguments,
    set_mapped_input,
)
from update_reconstruction_session import audit_session, evaluate_stop, refresh  # noqa: E402


class CompilePromptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.example = json.loads((V0 / "img2prompt" / "assets" / "reconstruction-spec.example.json").read_text(encoding="utf-8"))

    def test_verified_tag_blocks_compile_without_warnings(self) -> None:
        package = compile_spec(self.example, "weighted-tags")
        self.assertEqual(package["warnings"], [])
        self.assertEqual(package["positive_prompt_core"], "1girl, umbrella, rain, night, backlighting")
        self.assertIn("(umbrella:1.15)", package["positive_prompt_full"])
        self.assertEqual(package["tag_coverage"]["transparent umbrella"], ["umbrella"])

    def test_missing_tag_terms_is_explicitly_warned(self) -> None:
        spec = {
            "mode": "t2i",
            "target": "sdxl",
            "anchor_layout": ["vertical portrait"],
            "anchor_subject": ["one person"],
            "negative": ["extra person"],
        }
        package = compile_spec(spec, "weighted-tags")
        self.assertTrue(any(message.startswith("tag_terms_missing") for message in package["warnings"]))
        self.assertTrue(any(message.startswith("negative_tag_terms_missing") for message in package["warnings"]))

    def test_hosted_adapter_downgrades_unsupported_seed(self) -> None:
        adapter = read_adapter(V0 / "img2prompt" / "assets" / "model-adapter-hosted.example.json")
        package = compile_spec(self.example, adapter["profile"], adapter["supports_negative_prompt"], adapter)
        self.assertNotIn("seed", package["controls"])
        self.assertEqual(package["unsupported_controls"][0]["key"], "seed")
        self.assertTrue(any(message.startswith("unsupported_control") for message in package["warnings"]))

    def test_natural_prompt_has_core_and_full_layers(self) -> None:
        spec = {
            "mode": "t2i",
            "anchor_layout": ["vertical portrait"],
            "anchor_subject": ["one woman"],
            "scene_light": ["blue sky"],
            "medium": ["anime illustration"],
            "style_optional": ["soft pastel palette"],
        }
        package = compile_spec(spec, "natural")
        self.assertEqual(package["positive_prompt_core"], "vertical portrait. one woman. blue sky.")
        self.assertEqual(package["positive_prompt_full"], "vertical portrait. one woman. blue sky. anime illustration. soft pastel palette.")

    def test_direct_t2i_compile_removes_reference_only_controls(self) -> None:
        spec = {
            "mode": "t2i",
            "anchor_subject": ["one woman"],
            "controls": {"seed": 7, "reference_strength": 0.7, "denoise": 0.4, "mask_path": "mask.png"},
        }
        package = compile_spec(spec, "natural")
        self.assertEqual(package["controls"], {"seed": 7})
        self.assertEqual(
            {item["key"] for item in package["unsupported_controls"]},
            {"reference_strength", "denoise", "mask_path"},
        )
        self.assertTrue(any(message.startswith("mode_incompatible_control") for message in package["warnings"]))

    def test_non_weighted_profiles_make_emphasis_loss_explicit(self) -> None:
        spec = {
            "anchor_subject": ["one woman"],
            "tag_terms": ["1girl"],
            "emphasis": [{"text": "1girl", "weight": 1.2}],
        }
        natural = compile_spec(spec, "natural")
        tags = compile_spec(spec, "tags")
        self.assertTrue(any(message.startswith("emphasis_ignored") for message in natural["warnings"]))
        self.assertTrue(any(message.startswith("emphasis_ignored") for message in tags["warnings"]))

    def test_adapter_can_limit_controls_more_strictly_than_broad_capabilities(self) -> None:
        spec = {
            "mode": "img2img",
            "anchor_subject": ["one woman"],
            "controls": {"aspect_ratio": "3:2", "reference_strength": 0.65, "denoise": 0.35, "seed": 9, "steps": 30},
        }
        adapter = {
            "name": "reference-only-hosted-model",
            "profile": "natural",
            "supports_negative_prompt": False,
            "supports_weights": False,
            "supports_reference_image": True,
            "supports_seed": False,
            "supports_mask": False,
            "supported_modes": ["t2i", "img2img"],
            "supported_controls": ["aspect_ratio", "reference_strength"],
        }
        # Exercise the normalized adapter form that read_adapter returns.
        adapter.update({"notes": "", "supported_modes": ["img2img", "t2i"], "supported_controls": ["aspect_ratio", "reference_strength"]})
        package = compile_spec(spec, "natural", adapter=adapter)
        self.assertEqual(package["controls"], {"aspect_ratio": "3:2", "reference_strength": 0.65})
        self.assertEqual({item["key"] for item in package["unsupported_controls"]}, {"denoise", "seed", "steps"})
        self.assertTrue(any("does not declare it" in warning for warning in package["warnings"]))

    def test_adapter_rejects_a_mode_outside_its_declared_scope(self) -> None:
        spec = {"mode": "inpaint", "anchor_subject": ["one woman"], "controls": {"mask_path": "mask.png"}}
        adapter = {
            "name": "t2i-only-model",
            "profile": "natural",
            "supports_negative_prompt": False,
            "supports_weights": False,
            "supports_reference_image": False,
            "supports_seed": False,
            "supports_mask": False,
            "supported_modes": ["t2i"],
            "supported_controls": [],
            "notes": "",
        }
        package = compile_spec(spec, "natural", adapter=adapter)
        self.assertEqual(package["controls"], {})
        self.assertEqual(package["unsupported_controls"][0]["reason"], "adapter_mode_not_supported")

    def test_unset_controls_are_not_emitted(self) -> None:
        spec = {"anchor_subject": ["one woman"], "controls": {"seed": None, "aspect_ratio": "1:1", "denoise": None}}
        package = compile_spec(spec, "natural")
        self.assertEqual(package["controls"], {"aspect_ratio": "1:1"})

    def test_novelai_profile_uses_v4_numeric_tag_emphasis_without_duplicate_term(self) -> None:
        spec = {
            "target": "novelai-v4",
            "anchor_subject": ["one woman holding an umbrella"],
            "tag_terms": ["1girl", "umbrella"],
            "tag_blocks": {"layout": [], "subject": ["1girl", "umbrella"], "scene_light": [], "medium": [], "style_optional": []},
            "emphasis": [{"text": "umbrella", "weight": 1.15}],
        }
        package = compile_spec(spec, "novelai-tags")
        self.assertEqual(package["positive_prompt"], "1girl, 1.15::umbrella::")
        adapter = read_adapter(V0 / "img2prompt" / "assets" / "model-adapter-novelai-v4.example.json")
        self.assertEqual(adapter["profile"], "novelai-tags")


class IterationStopTests(unittest.TestCase):
    def session(self, scores: list[int], target: int = 60, maximum: int = 5) -> dict:
        return {
            "target_score": target,
            "max_rounds": maximum,
            "min_best_improvement": 5,
            "rounds": [{"round": index + 1, "score": score} for index, score in enumerate(scores)],
        }

    def test_target_reached(self) -> None:
        self.assertEqual(evaluate_stop(self.session([62]))["reason"], "target_reached")

    def test_stall_after_two_low_best_gains(self) -> None:
        result = evaluate_stop(self.session([40, 43, 45]))
        self.assertTrue(result["should_stop"])
        self.assertEqual(result["reason"], "stalled")

    def test_max_rounds(self) -> None:
        result = evaluate_stop(self.session([10, 20, 30], target=100, maximum=3))
        self.assertEqual(result["reason"], "max_rounds_reached")

    def test_audit_accepts_a_consistent_session_and_rejects_duplicate_candidates(self) -> None:
        session = self.session([40, 44])
        for index, item in enumerate(session["rounds"], start=1):
            item.update(
                {
                    "candidate": f"round-{index}.png",
                    "breakdown": {"composition": item["score"], "subject": 0, "light_environment": 0, "style_material": 0},
                    "largest_mismatches": ["example mismatch"],
                    "prompt_delta": ["example delta"],
                    "parameter_delta": {},
                    "control_delta": {},
                }
            )
        # Use score-valid rubric component values rather than the simplified helper values.
        session["rounds"][0]["breakdown"] = {"composition": 20, "subject": 10, "light_environment": 5, "style_material": 5}
        session["rounds"][0]["score"] = 40
        session["rounds"][1]["breakdown"] = {"composition": 20, "subject": 12, "light_environment": 7, "style_material": 5}
        session["rounds"][1]["score"] = 44
        refresh(session)
        self.assertEqual(audit_session(session), [])
        session["rounds"][1]["candidate"] = "round-1.png"
        codes = {item["code"] for item in audit_session(session)}
        self.assertIn("duplicate_candidate", codes)

    def test_audit_detects_stale_best_and_stop(self) -> None:
        session = self.session([62])
        session["rounds"][0].update(
            {
                "candidate": "round-1.png",
                "breakdown": {"composition": 20, "subject": 20, "light_environment": 12, "style_material": 10},
                "largest_mismatches": ["example mismatch"],
                "prompt_delta": ["baseline"],
                "parameter_delta": {},
                "control_delta": {},
            }
        )
        session["best"] = None
        session["stop"] = {"should_stop": False, "reason": "continue"}
        codes = {item["code"] for item in audit_session(session)}
        self.assertTrue({"best_mismatch", "stop_mismatch"}.issubset(codes))


class ReconstructionSpecLintTests(unittest.TestCase):
    def test_example_spec_is_clean(self) -> None:
        spec = json.loads((V0 / "img2prompt" / "assets" / "reconstruction-spec.example.json").read_text(encoding="utf-8"))
        self.assertEqual(lint(spec), [])

    def test_negative_tag_equivalents_are_not_duplicate_prompt_terms(self) -> None:
        spec = {
            "negative": ["watermark", "text"],
            "negative_tag_terms": ["watermark", "text"],
        }
        self.assertEqual(lint(spec), [])

    def test_conflicts_are_reported(self) -> None:
        spec = {
            "mode": "t2i",
            "anchor_layout": ["day", "night"],
            "tag_terms": ["1girl", "2girls"],
            "controls": {"denoise": 0.3},
            "tag_blocks": {"subject": ["1girl"], "unknown": ["2girls"]},
        }
        codes = {item["code"] for item in lint(spec)}
        self.assertTrue({"conflicting_anchor", "conflicting_subject_count", "t2i_with_i2i_controls", "unknown_tag_block", "tag_blocks_mismatch"}.issubset(codes))


class IterationDiagnosisTests(unittest.TestCase):
    def round(self, composition: int, subject: int, light: int, style: int) -> dict:
        return {
            "breakdown": {
                "composition": composition,
                "subject": subject,
                "light_environment": light,
                "style_material": style,
            },
            "largest_mismatches": ["example mismatch"],
        }

    def test_composition_uses_core_and_i2i_controls(self) -> None:
        result = diagnose(self.round(10, 25, 18, 18), "img2img")
        self.assertEqual(result["focus"], "composition")
        self.assertEqual(result["prompt_layer"], "core")
        self.assertIn("structural_or_reference_control", result["change_scope"])

    def test_t2i_does_not_assume_reference_control(self) -> None:
        result = diagnose(self.round(10, 25, 18, 18), "t2i")
        self.assertNotIn("structural_or_reference_control", result["change_scope"])
        self.assertIn("layout_anchor_prompt_and_seed_policy", result["change_scope"])

    def test_style_uses_full_layer(self) -> None:
        result = diagnose(self.round(25, 26, 18, 6), "img2img")
        self.assertEqual(result["focus"], "style_material")
        self.assertEqual(result["prompt_layer"], "full")


class ComfyWorkflowRunnerTests(unittest.TestCase):
    def test_custom_mapped_values_keep_json_types(self) -> None:
        values = dict(parse_set_arguments(["denoise=0.42", "flag=true", "sampler=euler", "regions=[1,2]"]))
        self.assertEqual(values["denoise"], 0.42)
        self.assertIs(values["flag"], True)
        self.assertEqual(values["sampler"], "euler")
        self.assertEqual(values["regions"], [1, 2])

    def test_reference_image_mapping_requires_an_explicit_existing_node(self) -> None:
        workflow = {"12": {"class_type": "LoadImage", "inputs": {"image": "old.png"}}}
        mapping = {"reference_image": {"node_id": "12", "input": "image"}}
        change = set_mapped_input(workflow, mapping, "reference_image", "img2prompt_reference.png")
        self.assertEqual(workflow["12"]["inputs"]["image"], "img2prompt_reference.png")
        self.assertEqual(change["key"], "reference_image")

    def test_upload_body_contains_file_and_overwrite_field(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "reference.png"
            source.write_bytes(b"not-a-real-png")
            body = multipart_upload_body("image", source, "upload.png", "boundary")
        self.assertIn(b'name="image"; filename="upload.png"', body)
        self.assertIn(b"not-a-real-png", body)
        self.assertIn(b'name="overwrite"', body)

    def test_explicit_seed_batch_requires_unique_small_integer_list(self) -> None:
        self.assertEqual(parse_seeds("11, 12,13"), [11, 12, 13])
        with self.assertRaises(ValueError):
            parse_seeds("11,11")
        with self.assertRaises(ValueError):
            parse_seeds("1,2,3,4,5,6,7,8,9")


class ComfyWorkflowInspectorTests(unittest.TestCase):
    @staticmethod
    def workflow() -> dict:
        return {
            "3": {
                "class_type": "KSampler",
                "inputs": {"seed": 42, "steps": 28, "cfg": 6.0, "denoise": 0.5},
            },
            "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "negative"}},
            "9": {"class_type": "CLIPTextEncode", "inputs": {"text": "positive"}},
            "12": {"class_type": "LoadImage", "inputs": {"image": "reference.png"}},
            "14": {"class_type": "LoadImageMask", "inputs": {"image": "mask.png"}},
            "2": {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
        }

    def test_inspector_reports_i2i_and_sampler_candidates_without_semantic_assignment(self) -> None:
        result = inspect(self.workflow())
        self.assertEqual({item["node_id"] for item in result["text_inputs"]}, {"6", "9"})
        self.assertEqual(result["image_loaders"][0]["node_id"], "12")
        self.assertEqual(result["mask_loaders"][0]["node_id"], "14")
        self.assertEqual({item["input"] for item in result["sampler_controls"]}, {"seed", "steps", "cfg", "denoise"})

    def test_explicit_mapping_is_checked_against_existing_api_inputs(self) -> None:
        workflow = self.workflow()
        mapping = build_mapping(workflow, ["positive_prompt=9:text", "reference_image=12:image", "denoise=3:denoise"])
        self.assertEqual(mapping["positive_prompt"], {"node_id": "9", "input": "text"})
        with self.assertRaises(ValueError):
            build_mapping(workflow, ["positive_prompt=9:missing"])

    def test_map_parser_rejects_ambiguous_syntax(self) -> None:
        with self.assertRaises(ValueError):
            parse_map_argument("positive_prompt=9")


class TagProposalTests(unittest.TestCase):
    def test_atomised_tag_queries_take_priority_over_prose_blocks(self) -> None:
        spec = {
            "anchor_subject": ["one woman holding an umbrella in a storm"],
            "tag_queries": {"subject": ["1girl", "umbrella"], "layout": [], "scene_light": [], "medium": [], "style_optional": []},
        }
        queries, source = collect_queries(spec)
        self.assertEqual(source, "tag_queries")
        self.assertEqual(queries["subject"], ["1girl", "umbrella"])

    def test_prose_fallback_is_explicit(self) -> None:
        queries, source = collect_queries({"anchor_subject": ["one woman"]})
        self.assertEqual(source, "semantic_blocks_fallback")
        self.assertEqual(queries["subject"], ["one woman"])

    def test_candidate_keeps_catalog_provenance(self) -> None:
        result = best_candidate(
            "umbrella",
            [{"tag": "umbrella", "label": "umbrella", "aliases": [], "post_count": 9, "wiki_url": "https://example.invalid/wiki", "source_file": "tags/object.yaml"}],
        )
        self.assertEqual(result["tag"], "umbrella")
        self.assertEqual(result["source_file"], "tags/object.yaml")


class ArtistResolutionTests(unittest.TestCase):
    def test_explicit_artist_name_resolves_to_a_verified_danbooru_term(self) -> None:
        result = resolve(V0, ["wlop"], recipe_limit=1)
        self.assertEqual(result["unresolved"], [])
        self.assertIn("artist:wlop", result["resolved"][0]["danbooru_prompt_terms"])
        self.assertEqual(result["resolved"][0]["records"][0]["name"], "wlop")

    def test_unknown_artist_is_not_fuzzily_rewritten(self) -> None:
        result = resolve(V0, ["definitely-not-an-artist-in-this-catalog"], recipe_limit=0)
        self.assertEqual(result["resolved"], [])
        self.assertEqual(result["unresolved"], ["definitely-not-an-artist-in-this-catalog"])


class GelbooruResumeTests(unittest.TestCase):
    def test_resume_prefers_persisted_page_and_preserves_seen_names(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "tags.jsonl"
            output.write_text('{"name":"tag_a"}\n{"name":"tag_b"}\n', encoding="utf-8")
            manifest_path = root / "import-manifest.json"
            manifest_path.write_text('{"next_pid": 17, "complete": false}', encoding="utf-8")
            seen, page, complete = resume_state(output, manifest_path, 100)
        self.assertEqual(seen, {"tag_a", "tag_b"})
        self.assertEqual(page, 17)
        self.assertFalse(complete)

    def test_manifest_write_is_resume_compatible(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "tags.jsonl"
            output.write_text('', encoding="utf-8")
            manifest = write_manifest(root / "import-manifest.json", output=output, records_total=200, records_written=100, next_pid=2, complete=False)
            seen, page, complete = resume_state(output, root / "import-manifest.json", 100)
        self.assertEqual(manifest["next_pid"], 2)
        self.assertEqual(page, 2)
        self.assertEqual(seen, set())
        self.assertFalse(complete)

    def test_catalog_summary_marks_completed_import_as_imported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            original_catalogs = build_catalogs.CATALOGS
            try:
                build_catalogs.CATALOGS = Path(directory)
                tag_directory = build_catalogs.CATALOGS / "tags" / "gelbooru"
                tag_directory.mkdir(parents=True)
                (tag_directory / "tags.jsonl").write_text('{"name":"tag_a"}\n', encoding="utf-8")
                (tag_directory / "import-manifest.json").write_text('{"complete": true}', encoding="utf-8")
                self.assertEqual(build_catalogs.gelbooru_summary()["status"], "imported")
                (tag_directory / "import-manifest.json").write_text('{"complete": false}', encoding="utf-8")
                self.assertEqual(build_catalogs.gelbooru_summary()["status"], "partial_import")
            finally:
                build_catalogs.CATALOGS = original_catalogs


class DressingDollImportTests(unittest.TestCase):
    def test_description_tags_are_normalized_and_counted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            (source / "images").mkdir()
            (source / "images" / "a.png.desc.txt").write_text(r"detached sleeves, magazine \(weapon\), detached sleeves,", encoding="utf-8")
            counts, files, tree_hash = collect(source)
        self.assertEqual(len(files), 1)
        self.assertEqual(counts["detached sleeves"], 2)
        self.assertEqual(counts["magazine (weapon)"], 1)
        self.assertEqual(len(tree_hash), 64)
        self.assertEqual(normalize_tag(r"  magazine \(weapon\)  "), "magazine (weapon)")


if __name__ == "__main__":
    unittest.main()
