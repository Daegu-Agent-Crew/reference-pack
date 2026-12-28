#!/usr/bin/env python3
"""reference-pack 검증기 (Python 3.9+ · 표준 라이브러리만).

팩 하나(packs/<id>/)에 대해 다음을 실제 파일로 확인한다.

  1. schema   — schemas/reference-pack.schema.json(Draft 2020-12)의 필수 필드·형식·하한(바닥선)
  2. sha256   — pack.json 자기 해시(sha256 키를 뺀 canonical JSON의 SHA-256)
  3. checksums — preview.png · tokens.css 실제 파일 SHA-256 대조 (preview는 PNG 서명·크기도)
  4. tokens.css — CSS Custom Properties(--ref-*)가 pack.json tokens 와 일치하는지
  5. contrast — WCAG AA 대비 계산 (일반 4.5:1 · 큰 글자 3:1 · UI 요소 3:1)
  6. fonts    — tokens.css의 Pretendard @font-face 5굵기(400~800) · Hahmlet 안내 · font_sources 구조

실행:
    python3 scripts/verify_pack.py                 # packs/ 전체
    python3 scripts/verify_pack.py packs/warm-paper-editorial
    python3 scripts/verify_pack.py --json          # 기계용 JSON
종료 코드: 통과 0 / 실패 1 / 입력 오류 2
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schemas" / "reference-pack.schema.json"
PACKS_DIR = REPO_ROOT / "packs"

PRETENDARD_WEIGHTS = {400, 500, 600, 700, 800}


# ──────────────────────────────────────────────────────────────────────────
# 1. 최소 JSON Schema(Draft 2020-12) 검증기 — 이 저장소 스키마가 쓰는 키워드만
# ──────────────────────────────────────────────────────────────────────────

def _type_ok(value, name: str) -> bool:
    if name == "object":
        return isinstance(value, dict)
    if name == "array":
        return isinstance(value, list)
    if name == "string":
        return isinstance(value, str)
    if name == "boolean":
        return isinstance(value, bool)
    if name == "null":
        return value is None
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return True


def _resolve_ref(ref: str, root: dict) -> dict:
    if not ref.startswith("#/"):
        raise ValueError(f"unsupported $ref: {ref}")
    node = root
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        node = node[part]
    return node


def _check_format(value: str, fmt: str) -> bool:
    if fmt == "date":
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            return False
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    if fmt == "date-time":
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
            return True
        except ValueError:
            return False
    return True


def validate_schema(instance, schema: dict, root: dict | None = None, path: str = "$") -> list[str]:
    """스키마 부분집합 검증기. 오류 메시지 목록을 돌려준다(빈 목록 = 통과)."""
    root = root if root is not None else schema
    errors: list[str] = []

    if "$ref" in schema:
        target = _resolve_ref(schema["$ref"], root)
        errors.extend(validate_schema(instance, target, root, path))

    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(instance, t) for t in types):
            errors.append(f"{path}: type {types} expected, got {type(instance).__name__}")
            return errors

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: must equal {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in {schema['enum']!r}")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: length {len(instance)} < minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: length {len(instance)} > maxLength {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"{path}: {instance!r} does not match {schema['pattern']!r}")
        if "format" in schema and not _check_format(instance, schema["format"]):
            errors.append(f"{path}: {instance!r} is not a valid {schema['format']}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")
        if "multipleOf" in schema:
            q = instance / schema["multipleOf"]
            if abs(q - round(q)) > 1e-9:
                errors.append(f"{path}: {instance} is not a multiple of {schema['multipleOf']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: {len(instance)} items < minItems {schema['minItems']}")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"{path}: {len(instance)} items > maxItems {schema['maxItems']}")
        if "items" in schema:
            for i, item in enumerate(instance):
                errors.extend(validate_schema(item, schema["items"], root, f"{path}[{i}]"))

    if isinstance(instance, dict):
        if "minProperties" in schema and len(instance) < schema["minProperties"]:
            errors.append(f"{path}: {len(instance)} properties < minProperties {schema['minProperties']}")
        if "maxProperties" in schema and len(instance) > schema["maxProperties"]:
            errors.append(f"{path}: {len(instance)} properties > maxProperties {schema['maxProperties']}")
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: missing required key '{key}'")
        props = schema.get("properties", {})
        additional = schema.get("additionalProperties", True)
        key_schema = schema.get("propertyNames")
        for key, value in instance.items():
            if isinstance(key_schema, dict):
                errors.extend(validate_schema(key, key_schema, root, f"{path}.<key:{key}>"))
            if key in props:
                errors.extend(validate_schema(value, props[key], root, f"{path}.{key}"))
            elif additional is False:
                errors.append(f"{path}: unexpected property '{key}'")
            elif isinstance(additional, dict):
                errors.extend(validate_schema(value, additional, root, f"{path}.{key}"))

    for sub in schema.get("allOf", []):
        errors.extend(validate_schema(instance, sub, root, path))
    if "oneOf" in schema:
        matched = 0
        for sub in schema["oneOf"]:
            if not validate_schema(instance, sub, root, path):
                matched += 1
        if matched != 1:
            errors.append(f"{path}: must match exactly one oneOf branch (matched {matched})")

    return errors


# ──────────────────────────────────────────────────────────────────────────
# 2. 해시 · 색 대비
# ──────────────────────────────────────────────────────────────────────────

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_pack_sha256(pack: dict) -> str:
    """sha256 키를 뺀 pack.json을 키 정렬·공백 없는 canonical JSON(UTF-8)으로 직렬화한 SHA-256."""
    q = {k: v for k, v in pack.items() if k != "sha256"}
    blob = json.dumps(q, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def parse_color(value: str) -> tuple[float, float, float, float]:
    """#RRGGBB · #RRGGBBAA · rgb() · rgba() → (r, g, b, a). r/g/b 0~255, a 0~1."""
    v = value.strip()
    if v.startswith("#"):
        h = v[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) == 6:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
        if len(h) == 8:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16) / 255.0)
        raise ValueError(f"bad hex color: {value!r}")
    m = re.fullmatch(r"rgba?\(([^)]+)\)", v, flags=re.I)
    if not m:
        raise ValueError(f"bad color: {value!r}")
    parts = [p for p in re.split(r"[,\s/]+", m.group(1).strip()) if p]
    if len(parts) not in (3, 4):
        raise ValueError(f"bad color: {value!r}")
    r, g, b = (float(parts[i]) for i in range(3))
    a = float(parts[3]) if len(parts) == 4 else 1.0
    return (r, g, b, a)


def composite_over(fg: tuple[float, float, float, float], bg: tuple[float, float, float, float]) -> tuple[float, float, float]:
    """반투명 fg를 bg 위에 합성한 실제로 보이는 불투명 rgb."""
    base = composite_over(bg, (255.0, 255.0, 255.0, 1.0)) if bg[3] < 1.0 else (bg[0], bg[1], bg[2])
    a = fg[3]
    return (
        fg[0] * a + base[0] * (1 - a),
        fg[1] * a + base[1] * (1 - a),
        fg[2] * a + base[2] * (1 - a),
    )


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    def channel(c: float) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg: str, bg: str) -> float:
    """WCAG 2.x 대비비. rgba는 아래 배경 위에 합성한 실제 보이는 색으로 계산한다."""
    fg_c = parse_color(fg)
    bg_c = parse_color(bg)
    bg_rgb = composite_over(bg_c, (255.0, 255.0, 255.0, 1.0))
    fg_rgb = composite_over(fg_c, (*bg_rgb, 1.0))
    l1 = relative_luminance(fg_rgb)
    l2 = relative_luminance(bg_rgb)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


# ──────────────────────────────────────────────────────────────────────────
# 3. tokens.css ↔ pack.json
# ──────────────────────────────────────────────────────────────────────────

# pack.json tokens 경로 → tokens.css 변수 이름 (SPEC 4절 매핑표와 같은 순서)
COLOR_VAR_MAP = [
    ("bg", "--ref-ground"),
    ("surface", "--ref-card"),
    ("extra.fill", "--ref-fill"),
    ("text", "--ref-text"),
    ("text_muted", "--ref-quiet"),
    ("border", "--ref-line"),
    ("accent", "--ref-key"),
    ("accent_text", "--ref-on-key"),
    ("extra.status-pass", "--ref-status-pass"),
    ("extra.status-pass-bg", "--ref-status-pass-bg"),
    ("extra.status-info", "--ref-status-info"),
    ("extra.status-info-bg", "--ref-status-info-bg"),
    ("extra.status-warn", "--ref-status-warn"),
    ("extra.status-warn-bg", "--ref-status-warn-bg"),
]
RADIUS_VAR_MAP = [
    ("sm", "--ref-radius-sm"),
    ("md", "--ref-radius-md"),
    ("lg", "--ref-radius-lg"),
    ("full", "--ref-radius-full"),
]
SPACING_VAR_MAP = [
    ("xs", "--ref-space-xs"),
    ("sm", "--ref-space-sm"),
    ("md", "--ref-space-md"),
    ("lg", "--ref-space-lg"),
    ("xl", "--ref-space-xl"),
    ("page_gutter", "--ref-page-gutter"),
]
FONT_VAR_MAP = [
    ("sans", "--ref-font-body"),
    ("serif", "--ref-font-display"),
    ("mono", "--ref-font-mono"),
]
SHADOW_VAR_MAP = [
    ("card", "--ref-shadow-card"),
    ("accent", "--ref-shadow-accent"),
]
SCALE_STEPS = ["display", "headline", "title", "deck", "body", "caption", "label"]
SCALE_SUFFIXES = [
    ("size_px", "size", "px"),
    ("weight", "weight", ""),
    ("line_height", "line-height", ""),
    ("letter_spacing_em", "letter-spacing", "em"),
]

COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
ROOT_BLOCK_RE = re.compile(r":root\s*\{([^}]*)\}", re.S)
DECL_RE = re.compile(r"(--[a-zA-Z0-9-]+)\s*:\s*([^;]+);")


def parse_root_css_vars(css_text: str) -> dict[str, str]:
    """tokens.css 주석을 걷어내고 :root 블록의 -- 커스텀 프로퍼티만 꺼낸다."""
    text = COMMENT_RE.sub("", css_text)
    block = ROOT_BLOCK_RE.search(text)
    if not block:
        return {}
    return {name: value.strip() for name, value in DECL_RE.findall(block.group(1))}


def _num(value) -> str:
    """12.5 → '12.5', 20 → '20', 1.7 → '1.7', -0.01 → '-0.01'."""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.10f}".rstrip("0").rstrip(".")


def _norm_color(value: str) -> str:
    v = re.sub(r"\s+", "", value).lower()
    if re.fullmatch(r"#[0-9a-f]{3}", v):
        v = "#" + "".join(c * 2 for c in v[1:])
    if v.startswith("rgba(") and v.endswith(")"):
        parts = v[5:-1].split(",")
        if len(parts) == 4 and parts[3] in ("1", "1.0"):
            v = "rgb(" + ",".join(parts[:3]) + ")"
    return v


def _norm_text(value: str) -> str:
    v = value.strip()
    v = re.sub(r"\s*!important\s*$", "", v)
    v = v.replace('"', "'")
    v = re.sub(r"\s+", " ", v)
    v = re.sub(r"\s*,\s*", ", ", v)
    return v


def _dig(d: dict, dotted: str):
    node = d
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def expected_css_vars(pack: dict) -> dict[str, tuple[str, str]]:
    """tokens.css 에서 기대하는 --ref-* 변수 → (종류, 정규화 값)."""
    tokens = pack.get("tokens", {})
    color = tokens.get("color", {})
    out: dict[str, tuple[str, str]] = {}
    for key, var in COLOR_VAR_MAP:
        raw = _dig(color, key)
        if raw is not None:
            out[var] = ("color", _norm_color(str(raw)))
    for key, var in RADIUS_VAR_MAP:
        raw = _dig(tokens, f"radius.{key}")
        if raw is not None:
            out[var] = ("text", f"{_num(raw)}px")
    for key, var in SPACING_VAR_MAP:
        raw = _dig(tokens, f"spacing.{key}")
        if raw is not None:
            out[var] = ("text", f"{_num(raw)}px")
    for key, var in FONT_VAR_MAP:
        raw = _dig(tokens, f"typography.fonts.{key}")
        if raw is not None:
            out[var] = ("text", _norm_text(str(raw)).lower())
    for key, var in SHADOW_VAR_MAP:
        raw = _dig(tokens, f"shadow.{key}")
        if raw is not None:
            out[var] = ("text", _norm_text(str(raw)).lower())
    scale = _dig(tokens, "typography.scale") or {}
    for step in SCALE_STEPS:
        spec = scale.get(step)
        if not isinstance(spec, dict):
            continue
        for field, suffix, unit in SCALE_SUFFIXES:
            if field not in spec:
                continue
            var = f"--ref-{step}-{suffix}"
            out[var] = ("text", f"{_num(spec[field])}{unit}")
    return out


def check_tokens_css(pack: dict, css_text: str) -> dict:
    expected = expected_css_vars(pack)
    actual = parse_root_css_vars(css_text)
    mismatches = []
    for var, (kind, want) in expected.items():
        if var not in actual:
            mismatches.append({"var": var, "issue": "missing", "expected": want})
            continue
        got_raw = actual[var]
        got = _norm_color(got_raw) if kind == "color" else _norm_text(got_raw).lower()
        if got != want:
            mismatches.append({"var": var, "issue": "mismatch", "expected": want, "actual": got})
    unknown = sorted(v for v in actual if v.startswith("--ref-") and v not in expected)
    return {
        "ok": not mismatches,
        "expected_count": len(expected),
        "matched_count": len(expected) - len(mismatches),
        "mismatches": mismatches,
        "extra_ref_vars": unknown,
    }


# ──────────────────────────────────────────────────────────────────────────
# 4. 대비 · 글꼴
# ──────────────────────────────────────────────────────────────────────────

COLOR_NAMES = {
    "bg": "color.bg",
    "surface": "color.surface",
    "fill": "color.extra.fill",
    "text": "color.text",
    "muted": "color.text_muted",
    "accent": "color.accent",
    "accent_text": "color.accent_text",
    "status-pass": "color.extra.status-pass",
    "status-pass-bg": "color.extra.status-pass-bg",
    "status-info": "color.extra.status-info",
    "status-info-bg": "color.extra.status-info-bg",
    "status-warn": "color.extra.status-warn",
    "status-warn-bg": "color.extra.status-warn-bg",
}

NORMAL_PAIRS = [
    ("text on ground", "text", "bg"),
    ("text on card", "text", "surface"),
    ("text on fill", "text", "fill"),
    ("quiet on ground", "muted", "bg"),
    ("quiet on card", "muted", "surface"),
    ("quiet on fill", "muted", "fill"),
    ("key on ground", "accent", "bg"),
    ("key on card", "accent", "surface"),
    ("key on fill", "accent", "fill"),
    ("on-key on key", "accent_text", "accent"),
    ("pass on pass-bg", "status-pass", "status-pass-bg"),
    ("pass on card", "status-pass", "surface"),
    ("info on info-bg", "status-info", "status-info-bg"),
    ("info on card", "status-info", "surface"),
    ("warn on warn-bg", "status-warn", "status-warn-bg"),
    ("warn on card", "status-warn", "surface"),
]
LARGE_PAIRS = [
    ("large text on ground", "text", "bg"),
    ("large text on card", "text", "surface"),
    ("large text on fill", "text", "fill"),
]
UI_PAIRS = [
    ("key on ground (ui)", "accent", "bg"),
    ("key on card (ui)", "accent", "surface"),
    ("key on fill (ui)", "accent", "fill"),
    ("pass on pass-bg (ui)", "status-pass", "status-pass-bg"),
    ("info on info-bg (ui)", "status-info", "status-info-bg"),
    ("warn on warn-bg (ui)", "status-warn", "status-warn-bg"),
]


def _color_of(pack: dict, name: str) -> str:
    return str(_dig(pack["tokens"], COLOR_NAMES[name]))


def check_contrast(pack: dict) -> dict:
    floor = pack.get("floor", {}).get("min_contrast", {})
    thresholds = {
        "normal": float(floor.get("normal_text", 4.5)),
        "large": float(floor.get("large_text", 3.0)),
        "ui": float(floor.get("ui_component", 3.0)),
    }
    groups = {"normal": NORMAL_PAIRS, "large": LARGE_PAIRS, "ui": UI_PAIRS}
    pairs = []
    mins = {}
    ok = True
    for group, plist in groups.items():
        threshold = thresholds[group]
        group_min = None
        for label, fg_name, bg_name in plist:
            fg_hex = _color_of(pack, fg_name)
            bg_hex = _color_of(pack, bg_name)
            ratio = round(contrast_ratio(fg_hex, bg_hex), 2)
            passed = ratio >= threshold
            ok = ok and passed
            group_min = ratio if group_min is None else min(group_min, ratio)
            pairs.append({
                "group": group,
                "name": label,
                "fg": fg_hex,
                "bg": bg_hex,
                "ratio": ratio,
                "threshold": threshold,
                "ok": passed,
            })
        mins[group] = group_min
    return {
        "ok": ok,
        "thresholds": thresholds,
        "min_normal": mins["normal"],
        "min_large": mins["large"],
        "min_ui": mins["ui"],
        "pair_count": len(pairs),
        "pairs": pairs,
    }


def check_floor(pack: dict) -> dict:
    floor = pack.get("floor", {})
    scale = _dig(pack.get("tokens", {}), "typography.scale") or {}
    errs = []
    checks = {}

    def need(actual, minimum, label):
        checks[label] = {"actual": actual, "minimum": minimum, "ok": actual is not None and actual >= minimum}
        if not checks[label]["ok"]:
            errs.append(f"{label}: {actual} < floor {minimum}")

    min_font = floor.get("min_font_px", {})
    need(_dig(scale, "body.size_px"), min_font.get("body", 15), "font.body")
    need(_dig(scale, "caption.size_px"), min_font.get("caption", 12.5), "font.caption")
    need(_dig(scale, "label.size_px"), min_font.get("label", 12.5), "font.label")
    return {"ok": not errs, "checks": checks, "errors": errs}


def check_fonts_css(css_text: str, pack: dict) -> dict:
    """tokens.css의 @font-face · Hahmlet 안내 · pack.json font_sources 구조."""
    text = COMMENT_RE.sub("", css_text)
    faces = re.findall(r"@font-face\s*\{([^}]*)\}", text)
    pretendard_weights = set()
    for body in faces:
        fam = re.search(r"font-family\s*:\s*['\"]?([^;'\"]+)", body)
        w = re.search(r"font-weight\s*:\s*([0-9]+)", body)
        if fam and fam.group(1).strip() == "Pretendard" and w:
            pretendard_weights.add(int(w.group(1)))
    errors = []
    if pretendard_weights != PRETENDARD_WEIGHTS:
        errors.append(f"Pretendard @font-face weights {sorted(pretendard_weights)} != {sorted(PRETENDARD_WEIGHTS)}")
    if "Hahmlet" not in css_text:
        errors.append("tokens.css has no Hahmlet font guide")

    sources = pack.get("font_sources") or []
    families = {s.get("family") for s in sources}
    for needed in ("Pretendard", "Hahmlet"):
        if needed not in families:
            errors.append(f"font_sources missing family {needed}")
    for s in sources:
        if s.get("license") and "OFL" not in str(s.get("license")):
            errors.append(f"font_sources[{s.get('family')}]: license should be OFL, got {s.get('license')!r}")
        for f in s.get("files", []):
            if not re.fullmatch(r"[0-9a-f]{64}", str(f.get("sha256", ""))):
                errors.append(f"font_sources[{s.get('family')}]: bad file sha256")
            if not str(f.get("url", "")).startswith("https://"):
                errors.append(f"font_sources[{s.get('family')}]: file url must be https")
    return {"ok": not errors, "pretendard_weights": sorted(pretendard_weights), "errors": errors}


def png_info(path: Path) -> dict:
    data = path.read_bytes()[:32]
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return {"png": False, "width": None, "height": None}
    if len(data) >= 24 and data[12:16] == b"IHDR":
        return {
            "png": True,
            "width": int.from_bytes(data[16:20], "big"),
            "height": int.from_bytes(data[20:24], "big"),
        }
    return {"png": True, "width": None, "height": None}


# ──────────────────────────────────────────────────────────────────────────
# 5. 팩 하나 검증
# ──────────────────────────────────────────────────────────────────────────

def verify_pack_dir(pack_dir: str | Path, schema_path: str | Path = SCHEMA_PATH) -> dict:
    pack_dir = Path(pack_dir)
    schema_path = Path(schema_path)
    result: dict = {"ok": False, "dir": str(pack_dir), "errors": []}

    pack_file = pack_dir / "pack.json"
    if not pack_file.is_file():
        result["errors"].append(f"missing {pack_file}")
        return result
    try:
        pack = json.loads(pack_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        result["errors"].append(f"pack.json is not valid JSON: {exc}")
        return result
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        result["errors"].append(f"schema not readable: {exc}")
        return result

    result["id"] = pack.get("id")
    result["version"] = pack.get("version")
    result["status"] = pack.get("status")
    result["name"] = pack.get("name")

    # 1) schema
    schema_errors = validate_schema(pack, schema)
    if pack.get("id") and pack.get("id") != pack_dir.name:
        schema_errors.append(f"$.id: '{pack.get('id')}' must equal folder name '{pack_dir.name}'")
    result["schema"] = {"ok": not schema_errors, "errors": schema_errors}

    # 2) self sha256
    actual_sha = canonical_pack_sha256(pack)
    declared = pack.get("sha256", "")
    self_ok = isinstance(declared, str) and declared == actual_sha
    result["sha256_self"] = {
        "ok": self_ok,
        "declared": declared,
        "computed": actual_sha,
    }

    # 3) checksums + preview
    checksums = pack.get("checksums") if isinstance(pack.get("checksums"), dict) else {}
    checksum_report = {"ok": True, "files": {}}
    errors_cs = []
    for required in ("preview.png", "tokens.css"):
        if required not in checksums:
            errors_cs.append(f"checksums missing '{required}'")
    for name, expected in checksums.items():
        if "/" in name or "\\" in name or name in (".", ".."):
            errors_cs.append(f"checksums key '{name}' must be a plain file name")
            continue
        path = pack_dir / name
        if not path.is_file():
            errors_cs.append(f"checksums file '{name}' does not exist")
            checksum_report["files"][name] = {"ok": False, "issue": "missing"}
            continue
        actual = sha256_file(path)
        ok = isinstance(expected, str) and actual == expected
        if not ok:
            errors_cs.append(f"checksums['{name}'] mismatch: declared {expected} actual {actual}")
        entry = {"ok": ok, "declared": expected, "actual": actual, "bytes": path.stat().st_size}
        if name == "preview.png":
            info = png_info(path)
            entry.update(info)
            if not info["png"]:
                errors_cs.append("preview.png is not a PNG file")
        checksum_report["files"][name] = entry
    checksum_report["ok"] = not errors_cs
    checksum_report["errors"] = errors_cs
    result["checksums"] = checksum_report

    # 4) tokens.css ↔ pack.json
    css_path = pack_dir / "tokens.css"
    css_text = css_path.read_text(encoding="utf-8") if css_path.is_file() else ""
    tokens_report = check_tokens_css(pack, css_text) if css_text else {
        "ok": False, "expected_count": 0, "matched_count": 0,
        "mismatches": [{"var": "*", "issue": "tokens.css missing"}], "extra_ref_vars": [],
    }
    result["tokens_css"] = tokens_report

    # 5) contrast
    try:
        result["contrast"] = check_contrast(pack)
    except (KeyError, TypeError, ValueError) as exc:
        result["contrast"] = {"ok": False, "error": str(exc)}

    # 6) floor + fonts
    try:
        result["floor"] = check_floor(pack)
    except (KeyError, TypeError, ValueError) as exc:
        result["floor"] = {"ok": False, "error": str(exc)}
    result["fonts"] = check_fonts_css(css_text, pack)

    section_ok = all(
        bool(result.get(key, {}).get("ok"))
        for key in ("schema", "sha256_self", "checksums", "tokens_css", "contrast", "floor", "fonts")
    )
    result["ok"] = section_ok
    if not section_ok:
        for key in ("schema", "sha256_self", "checksums", "tokens_css", "contrast", "floor", "fonts"):
            section = result.get(key, {})
            if not section.get("ok"):
                result["errors"].append(f"{key} check failed")
    return result


def verify_all(packs_dir: str | Path = PACKS_DIR) -> list[dict]:
    packs_dir = Path(packs_dir)
    dirs = sorted(p for p in packs_dir.iterdir() if p.is_dir() and (p / "pack.json").is_file())
    return [verify_pack_dir(p) for p in dirs]


# ──────────────────────────────────────────────────────────────────────────
# 6. CLI
# ──────────────────────────────────────────────────────────────────────────

def _print_human(result: dict) -> None:
    mark = "PASS" if result["ok"] else "FAIL"
    ident = f"{result.get('id', '?')} {result.get('version', '?')} ({result.get('status', '?')})"
    print(f"[{mark}] {result['dir']} — {ident}")
    if result.get("errors") and not result.get("schema"):
        for e in result["errors"]:
            print(f"  ! {e}")
        return
    schema = result.get("schema", {})
    print(f"  schema .................. {'ok' if schema.get('ok') else 'FAIL'}"
          + ("" if schema.get("ok") else f" ({len(schema.get('errors', []))} errors)"))
    for e in schema.get("errors", [])[:8]:
        print(f"      - {e}")
    sha = result.get("sha256_self", {})
    print(f"  pack sha256 ............. {'ok' if sha.get('ok') else 'FAIL'} ({str(sha.get('computed', ''))[:16]}…)")
    cs = result.get("checksums", {})
    file_bits = ", ".join(
        f"{name} {'ok' if info.get('ok') else 'FAIL'}"
        + (f" {info['width']}×{info['height']}" if name == "preview.png" and info.get("width") else "")
        for name, info in cs.get("files", {}).items()
    )
    print(f"  checksums ............... {'ok' if cs.get('ok') else 'FAIL'} ({file_bits})")
    for e in cs.get("errors", [])[:8]:
        print(f"      - {e}")
    tc = result.get("tokens_css", {})
    print(f"  tokens.css ↔ pack.json .. {'ok' if tc.get('ok') else 'FAIL'} "
          f"({tc.get('matched_count', 0)}/{tc.get('expected_count', 0)} tokens match)")
    for m in tc.get("mismatches", [])[:8]:
        print(f"      - {m}")
    ct = result.get("contrast", {})
    if "pairs" in ct:
        print(f"  contrast ................ {'ok' if ct.get('ok') else 'FAIL'} — "
              f"min normal {ct.get('min_normal')}:1 · min large {ct.get('min_large')}:1 · "
              f"min ui {ct.get('min_ui')}:1 ({ct.get('pair_count')} pairs)")
        for p in ct["pairs"]:
            if not p["ok"]:
                print(f"      - {p['name']}: {p['ratio']}:1 < {p['threshold']}:1")
    else:
        print(f"  contrast ................ FAIL ({ct.get('error')})")
    fl = result.get("floor", {})
    if "checks" in fl:
        bits = ", ".join(f"{k} {v['actual']}px≥{v['minimum']}px" for k, v in fl["checks"].items())
        print(f"  floor ................... {'ok' if fl.get('ok') else 'FAIL'} ({bits})")
    else:
        print(f"  floor ................... FAIL ({fl.get('error')})")
    fonts = result.get("fonts", {})
    print(f"  fonts ................... {'ok' if fonts.get('ok') else 'FAIL'} "
          f"(Pretendard {fonts.get('pretendard_weights')}, Hahmlet guide)")
    for e in fonts.get("errors", [])[:8]:
        print(f"      - {e}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="reference-pack 검증기")
    parser.add_argument("packs", nargs="*", help="팩 폴더 경로(없으면 packs/ 전체)")
    parser.add_argument("--all", action="store_true", help="packs/ 아래 모든 팩 검증(기본)")
    parser.add_argument("--json", action="store_true", help="JSON으로 출력")
    parser.add_argument("--schema", default=str(SCHEMA_PATH), help="스키마 파일 경로")
    args = parser.parse_args(argv)

    targets = [Path(p) for p in args.packs]
    if not targets:
        if not PACKS_DIR.is_dir():
            print(f"packs directory not found: {PACKS_DIR}", file=sys.stderr)
            return 2
        targets = sorted(p for p in PACKS_DIR.iterdir() if p.is_dir() and (p / "pack.json").is_file())
    if not targets:
        print("no packs found", file=sys.stderr)
        return 2
    missing = [str(t) for t in targets if not t.is_dir()]
    if missing:
        print(f"pack directory not found: {', '.join(missing)}", file=sys.stderr)
        return 2

    results = [verify_pack_dir(t, args.schema) for t in targets]
    if args.json:
        print(json.dumps({"ok": all(r["ok"] for r in results), "packs": results}, ensure_ascii=False, indent=2))
    else:
        for r in results:
            _print_human(r)
        ok_count = sum(1 for r in results if r["ok"])
        print(f"\n{ok_count}/{len(results)} pack(s) passed")
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
