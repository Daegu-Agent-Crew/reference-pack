"""verify_pack.py 단위·회귀 테스트 (unittest · 표준 라이브러리만).

실행: python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import verify_pack as vp  # noqa: E402

PACK_DIR = REPO_ROOT / "packs" / "warm-paper-editorial"
SCHEMA_PATH = REPO_ROOT / "schemas" / "reference-pack.schema.json"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class RepoPackTests(unittest.TestCase):
    """저장소에 들어 있는 실제 팩이 통과해야 한다."""

    def test_real_pack_passes_all_checks(self):
        result = vp.verify_pack_dir(PACK_DIR)
        self.assertTrue(result["ok"], json.dumps(result, ensure_ascii=False, indent=2)[:4000])
        self.assertTrue(result["schema"]["ok"])
        self.assertTrue(result["sha256_self"]["ok"])
        self.assertTrue(result["checksums"]["ok"])
        self.assertTrue(result["tokens_css"]["ok"])
        self.assertTrue(result["contrast"]["ok"])
        self.assertTrue(result["floor"]["ok"])
        self.assertTrue(result["fonts"]["ok"])

    def test_pack_identity(self):
        pack = _load(PACK_DIR / "pack.json")
        self.assertEqual(pack["id"], "warm-paper-editorial")
        self.assertEqual(pack["version"], "1.0.0")
        self.assertEqual(pack["status"], "adopted")
        self.assertEqual(pack["id"], PACK_DIR.name)

    def test_repo_has_expected_layout(self):
        for rel in (
            "SPEC.md",
            "README.md",
            "schemas/reference-pack.schema.json",
            "packs/warm-paper-editorial/pack.json",
            "packs/warm-paper-editorial/tokens.css",
            "packs/warm-paper-editorial/preview.png",
            "packs/warm-paper-editorial/README.md",
            "scripts/verify_pack.py",
            "tests/test_verify_pack.py",
            ".github/workflows/ci.yml",
        ):
            self.assertTrue((REPO_ROOT / rel).is_file(), rel)

    def test_preview_is_840x1680_png(self):
        info = vp.png_info(PACK_DIR / "preview.png")
        self.assertTrue(info["png"])
        self.assertEqual((info["width"], info["height"]), (840, 1680))

    def test_cli_exit_code_zero_on_repo_pack(self):
        import io
        from contextlib import redirect_stdout

        with redirect_stdout(io.StringIO()):
            self.assertEqual(vp.main([str(PACK_DIR)]), 0)

    def test_tokens_css_matches_pack(self):
        pack = _load(PACK_DIR / "pack.json")
        css = (PACK_DIR / "tokens.css").read_text(encoding="utf-8")
        report = vp.check_tokens_css(pack, css)
        self.assertTrue(report["ok"], report["mismatches"])
        self.assertEqual(report["matched_count"], 57)
        self.assertEqual(report["extra_ref_vars"], [])

    def test_font_binaries_are_not_bundled(self):
        binary_ext = {".ttf", ".otf", ".woff", ".woff2"}
        found = [p for p in REPO_ROOT.rglob("*") if p.is_file() and p.suffix.lower() in binary_ext]
        self.assertEqual(found, [])


class ContrastTests(unittest.TestCase):
    """WCAG 2.x 대비 계산."""

    def test_black_on_white_is_21(self):
        self.assertAlmostEqual(vp.contrast_ratio("#000000", "#ffffff"), 21.0, places=2)

    def test_known_wcag_gray(self):
        # #767676 on #FFFFFF 는 WCAG AA 경계(≈4.54:1)로 널리 쓰이는 조합
        self.assertAlmostEqual(vp.contrast_ratio("#767676", "#FFFFFF"), 4.54, places=2)

    def test_hex_is_case_insensitive_and_short_hex_expands(self):
        self.assertAlmostEqual(vp.contrast_ratio("#201D18", "#FFFEFB"), vp.contrast_ratio("#201d18", "#fffefb"), places=6)

    def test_rgba_is_composited_over_background(self):
        # 반투명 검정(50%) 을 흰 배경 위에 합성하면 127.5 회색 → 흰 배경 대비 ≈ 3.98:1
        self.assertAlmostEqual(vp.contrast_ratio("rgba(0, 0, 0, 0.5)", "#FFFFFF"), 3.98, places=2)
        self.assertLess(vp.contrast_ratio("rgba(0, 0, 0, 0.5)", "#FFFFFF"),
                        vp.contrast_ratio("#000000", "#FFFFFF"))

    def test_warm_pack_minimum_ratios(self):
        pack = _load(PACK_DIR / "pack.json")
        report = vp.check_contrast(pack)
        self.assertTrue(report["ok"])
        self.assertGreaterEqual(report["min_normal"], 4.5)
        self.assertGreaterEqual(report["min_large"], 3.0)
        self.assertGreaterEqual(report["min_ui"], 3.0)
        self.assertAlmostEqual(report["min_normal"], 5.44, places=2)  # quiet on fill
        self.assertAlmostEqual(vp.contrast_ratio(pack["tokens"]["color"]["text"], pack["tokens"]["color"]["bg"]), 15.16, places=2)


class SchemaTests(unittest.TestCase):
    """스키마가 필수 필드와 바닥선 하한을 강제한다."""

    def setUp(self):
        self.schema = _load(SCHEMA_PATH)
        self.pack = _load(PACK_DIR / "pack.json")

    def _errs(self, pack):
        return vp.validate_schema(pack, self.schema)

    def test_valid_pack_has_no_errors(self):
        self.assertEqual(self._errs(self.pack), [])

    def test_missing_required_field(self):
        bad = copy.deepcopy(self.pack)
        del bad["tokens"]
        errs = self._errs(bad)
        self.assertTrue(any("missing required key 'tokens'" in e for e in errs), errs)

    def test_missing_checksums_rejected(self):
        bad = copy.deepcopy(self.pack)
        del bad["checksums"]
        errs = self._errs(bad)
        self.assertTrue(any("missing required key 'checksums'" in e for e in errs), errs)

    def test_checksums_require_preview_and_tokens(self):
        bad = copy.deepcopy(self.pack)
        bad["checksums"].pop("preview.png")
        errs = self._errs(bad)
        self.assertTrue(any("preview.png" in e for e in errs), errs)

    def test_unknown_top_level_property_rejected(self):
        bad = copy.deepcopy(self.pack)
        bad["bogus"] = 1
        errs = self._errs(bad)
        self.assertTrue(any("unexpected property 'bogus'" in e for e in errs), errs)

    def test_floor_cannot_be_lowered(self):
        bad = copy.deepcopy(self.pack)
        bad["floor"]["min_font_px"]["body"] = 14
        self.assertTrue(any("minimum 15" in e for e in self._errs(bad)))

    def test_contrast_floor_cannot_be_lowered(self):
        bad = copy.deepcopy(self.pack)
        bad["floor"]["min_contrast"]["normal_text"] = 3.0
        self.assertTrue(any("minimum 4.5" in e for e in self._errs(bad)))

    def test_touch_target_floor_cannot_be_lowered(self):
        bad = copy.deepcopy(self.pack)
        bad["floor"]["min_touch_target_px"] = 40
        self.assertTrue(any("minimum 44" in e for e in self._errs(bad)))

    def test_overlap_must_be_zero(self):
        bad = copy.deepcopy(self.pack)
        bad["floor"]["max_overlap_count"] = 1
        self.assertTrue(any("must equal 0" in e for e in self._errs(bad)))

    def test_typography_body_scale_cannot_be_under_15(self):
        bad = copy.deepcopy(self.pack)
        bad["tokens"]["typography"]["scale"]["body"]["size_px"] = 14
        self.assertTrue(any("minimum 15" in e for e in self._errs(bad)))

    def test_version_must_be_semver(self):
        for version, ok in (("1.0.0", True), ("v1", False), ("1.0", False), ("01.0.0", False)):
            pack = copy.deepcopy(self.pack)
            pack["version"] = version
            errs = [e for e in self._errs(pack) if e.startswith("$.version")]
            self.assertEqual(not errs, ok, f"version={version}: {errs}")

    def test_status_enum(self):
        bad = copy.deepcopy(self.pack)
        bad["status"] = "final"
        self.assertTrue(any("not in" in e for e in self._errs(bad)))

    def test_media_rules_need_all_five(self):
        bad = copy.deepcopy(self.pack)
        del bad["media_rules"]["game"]
        self.assertTrue(any("missing required key 'game'" in e for e in self._errs(bad)))

    def test_evolution_requires_human_choice(self):
        bad = copy.deepcopy(self.pack)
        bad["evolution"]["promotion"]["requires_human_choice"] = False
        self.assertTrue(any("must equal True" in e for e in self._errs(bad)))

    def test_font_source_sha_must_be_hex64(self):
        bad = copy.deepcopy(self.pack)
        bad["font_sources"][0]["files"][0]["sha256"] = "not-a-sha"
        self.assertTrue(any("does not match" in e for e in self._errs(bad)))


class HashTests(unittest.TestCase):
    def test_canonical_hash_ignores_key_order(self):
        pack = _load(PACK_DIR / "pack.json")
        reordered = dict(reversed(list(pack.items())))
        self.assertEqual(vp.canonical_pack_sha256(pack), vp.canonical_pack_sha256(reordered))

    def test_canonical_hash_changes_with_content(self):
        pack = _load(PACK_DIR / "pack.json")
        changed = copy.deepcopy(pack)
        changed["summary"] = changed["summary"] + " (변경)"
        self.assertNotEqual(vp.canonical_pack_sha256(pack), vp.canonical_pack_sha256(changed))

    def test_declared_sha_matches_computed(self):
        pack = _load(PACK_DIR / "pack.json")
        self.assertEqual(pack["sha256"], vp.canonical_pack_sha256(pack))

    def test_checksum_fields_match_files(self):
        pack = _load(PACK_DIR / "pack.json")
        for name, expected in pack["checksums"].items():
            self.assertEqual(vp.sha256_file(PACK_DIR / name), expected, name)


class TamperTests(unittest.TestCase):
    """사본을 망가뜨려 검증기가 실제로 잡아내는지 본다."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="refpack-test-"))
        self.pack_dir = self.tmp / "warm-paper-editorial"
        shutil.copytree(PACK_DIR, self.pack_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_copy_passes_before_tamper(self):
        self.assertTrue(vp.verify_pack_dir(self.pack_dir)["ok"])

    def test_tokens_css_value_mismatch_detected(self):
        css_path = self.pack_dir / "tokens.css"
        css = css_path.read_text(encoding="utf-8")
        css_path.write_text(css.replace("--ref-key: #4F5527;", "--ref-key: #000000;"), encoding="utf-8")
        result = vp.verify_pack_dir(self.pack_dir)
        self.assertFalse(result["ok"])
        self.assertFalse(result["tokens_css"]["ok"])
        self.assertFalse(result["checksums"]["ok"])  # 파일 해시도 바뀌었다
        mismatch_vars = [m["var"] for m in result["tokens_css"]["mismatches"]]
        self.assertIn("--ref-key", mismatch_vars)

    def test_tokens_css_missing_var_detected(self):
        css_path = self.pack_dir / "tokens.css"
        css = css_path.read_text(encoding="utf-8")
        css_path.write_text(css.replace("--ref-radius-md: 20px;", ""), encoding="utf-8")
        result = vp.verify_pack_dir(self.pack_dir)
        self.assertFalse(result["tokens_css"]["ok"])
        self.assertTrue(any(m["var"] == "--ref-radius-md" and m["issue"] == "missing" for m in result["tokens_css"]["mismatches"]))

    def test_preview_tamper_detected(self):
        with (self.pack_dir / "preview.png").open("ab") as fh:
            fh.write(b"x")
        result = vp.verify_pack_dir(self.pack_dir)
        self.assertFalse(result["ok"])
        self.assertFalse(result["checksums"]["files"]["preview.png"]["ok"])

    def test_self_hash_tamper_detected(self):
        pack_path = self.pack_dir / "pack.json"
        pack = _load(pack_path)
        pack["summary"] = pack["summary"] + " 바뀜"
        _write(pack_path, pack)
        result = vp.verify_pack_dir(self.pack_dir)
        self.assertFalse(result["ok"])
        self.assertFalse(result["sha256_self"]["ok"])

    def test_checksum_tamper_detected(self):
        pack_path = self.pack_dir / "pack.json"
        pack = _load(pack_path)
        pack["checksums"]["tokens.css"] = "0" * 64
        # 자기 해시는 맞춰 준다 — 그래도 파일 해시 대조에서 잡혀야 한다
        pack["sha256"] = vp.canonical_pack_sha256(pack)
        _write(pack_path, pack)
        result = vp.verify_pack_dir(self.pack_dir)
        self.assertFalse(result["ok"])
        self.assertFalse(result["checksums"]["files"]["tokens.css"]["ok"])
        self.assertTrue(result["sha256_self"]["ok"])

    def test_folder_id_mismatch_detected(self):
        other = self.tmp / "other-name"
        shutil.copytree(self.pack_dir, other)
        result = vp.verify_pack_dir(other)
        self.assertFalse(result["schema"]["ok"])
        self.assertTrue(any("must equal folder name" in e for e in result["schema"]["errors"]))

    def test_missing_pack_json_is_reported(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        result = vp.verify_pack_dir(empty)
        self.assertFalse(result["ok"])
        self.assertTrue(any("missing" in e for e in result["errors"]))

    def test_missing_preview_file_is_reported(self):
        (self.pack_dir / "preview.png").unlink()
        result = vp.verify_pack_dir(self.pack_dir)
        self.assertFalse(result["checksums"]["ok"])
        self.assertEqual(result["checksums"]["files"]["preview.png"]["issue"], "missing")


class CliTests(unittest.TestCase):
    def test_missing_dir_returns_2(self):
        self.assertEqual(vp.main(["/nonexistent/reference-pack-dir"]), 2)

    def test_json_output_shape(self):
        import io
        from contextlib import redirect_stdout

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = vp.main([str(PACK_DIR), "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertTrue(data["ok"])
        self.assertEqual(len(data["packs"]), 1)


if __name__ == "__main__":
    unittest.main()
