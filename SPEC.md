# 대구루 레퍼런스 시스템 규격 (reference-pack v1.0)

- 상태: **정식 1판** — 공용 무드 팩 `warm-paper-editorial@1.0.0` 채택(adopted) (2026-12-28) · 매체별 팩 3종 `weekly-card`·`column-sharp`·`game-botw` 추가(candidate, 2026-12-31)
- 위치: `Daegu-Agent-Crew/reference-pack`
- 짝 파일: [`schemas/reference-pack.schema.json`](./schemas/reference-pack.schema.json) (JSON Schema Draft 2020-12) · [`packs/warm-paper-editorial/`](./packs/warm-paper-editorial/) · [`packs/weekly-card/`](./packs/weekly-card/) · [`packs/column-sharp/`](./packs/column-sharp/) · [`packs/game-botw/`](./packs/game-botw/) · [`scripts/verify_pack.py`](./scripts/verify_pack.py)

---

## 0. 한눈 요약 — 탄탄한 뼈대 + 갈아 끼우는 팩 + 진화 루프

| 층 | 무엇 | 바뀌나? | 이 문서에서 |
|---|---|---|---|
| **1층 · 뼈대** | 전 제작물 공통 바닥선(최소 글자·대비·겹침 0·깨진 링크 0·터치 44px·필수 메타) | **고정** — 팩은 더 엄격하게만 가능 | 2절 `floor` |
| **2층 · 팩** | 무드·매체별 토큰과 규칙 (`tokens`, `checksums`, `media_rules`, `good_examples`, `anti_patterns`, `prompt_slots`) | 자유 교체 | 3~4절 |
| **3층 · 진화 루프** | `best/` 승격, 버전 `1.0.0 → 1.0.1 → 2.0.0`, `artifact-gate` 영수증 기록 | 계속 좋아짐 | 5~6절 |

첫 채택 팩은 **`warm-paper-editorial` (D · 웜 페이퍼 시트)** — 사용자가 v3 시안 4안 중에서 골라 확정한 무드다. 무드·색·글꼴은 고정 사실이 아니라 **팩 단위로 갈아 끼우는 값**이고, 바뀌지 않는 것은 바닥선과 진화 규칙뿐이다.

---

## 1. 팩 하나의 표준 폴더

```
packs/<id>/                      예: packs/warm-paper-editorial/
  pack.json                      ← 이 스키마를 따르는 팩 본체 (필수)
  tokens.css                     ← CSS Custom Properties 구현 (필수 · 체크섬 대상)
  preview.png                    ← 대표 렌더 미리보기 (필수 · 체크섬 대상)
  README.md                      ← 적용법(import / pack.json 참조)
  SHA256SUMS                     ← (매체별 팩) preview.png·tokens.css sha256sum 목록 — pack.json.checksums에 포함
  best/                          ← (생겨나면) 승격된 기준작
    <날짜>-<이름>.png|md|json
  anti/                          ← (선택) 실제 실패 사례 이미지·글이 있으면
```

- `pack.json`의 `id`와 폴더 이름 `<id>`는 같아야 합니다.
- 팩 파일은 `pack.json` 하나로 끝납니다. `tokens.css`·`preview.png`는 그 팩을 그대로 옮겨 쓰기 위한 실행 형식이며, `pack.json.checksums`가 두 파일의 SHA-256을 묶습니다.
- 글꼴 바이너리는 저장소에 넣지 않습니다. `font_sources`에 공식 출처·버전·라이선스(OFL)·CDN URL·SHA-256만 적습니다.

---

## 2. 고정 바닥선 (`floor`) — 스키마가 하한을 강제

| 항목 | 최소값(고정) | 무엇을 막나 | 검사 방법 |
|---|---|---|---|
| 본문 글자 `min_font_px.body` | **15px** | 모바일에서 본문이 작아 읽기 힘든 것 | 렌더 DOM 실측 최소 `font-size` |
| 캡션 `min_font_px.caption` | **12.5px** | 캡션·출처가 10px대로 쪼그라드는 것 | 위와 동일 |
| 라벨 `min_font_px.label` | **12.5px** | 배지·지표 라벨이 안 보이는 것 | 위와 동일 |
| 일반 텍스트 대비 `min_contrast.normal_text` | **4.5 : 1** (WCAG AA) | 연회색 글이 배경에 묻히는 것 | 실제 합성 배경색 대비 계산 |
| 큰 텍스트 대비 `min_contrast.large_text` | **3.0 : 1** | 큰 제목도 저대비인 것 | 24px+ 또는 18.66px+ bold |
| UI 요소 대비 `min_contrast.ui_component` | **3.0 : 1** | 버튼·상태 포인트가 안 보이는 것 | 대비 계산 |
| 겹침 `max_overlap_count` | **0** | 글자/블록이 서로 덮는 것 | 주요 블록 rect 교차 검사 |
| 깨진 링크 `broken_links_allowed` | **0** | CTA·보조 링크 404 | `artifact-gate` url 칸 |
| 터치 타깃 `min_touch_target_px` | **44px** | 핵심 버튼이 손가락보다 작은 것 | CTA 높이 실측 |
| 가로 넘침 `no_horizontal_overflow` | **true** (390px 폭) | 옆으로 밀리는 화면 | `scrollWidth ≤ 390` |

> **원칙**: 팩은 `floor` 값을 *올려서* 더 엄격하게만 정의할 수 있습니다. 스키마의 `minimum`/`const`가 이를 기계적으로 강제하므로 느슨하게 낮출 수 없습니다.
> 대비 측정 때는 반투명 배경(rgba)을 아래 배경 위에 합성한 **실제 보이는 색**으로 계산합니다 (`verify_pack.py`의 `contrast_ratio`).

---

## 3. `pack.json` 필수 메타

| 필드 | 형식 | 설명 |
|---|---|---|
| `schema_version` | `"1.0"` 고정 | 이 규격의 버전 |
| `id` | `^[a-z0-9][a-z0-9-]{1,38}[a-z0-9]$` | 팩 슬러그. 폴더명과 일치. 예: `warm-paper-editorial` |
| `version` | 시맨틱 `M.m.p` | `1.0.0` → `1.0.1` → `2.0.0` |
| `kind` | `"mood"` \| `"media"` \| `"hybrid"` | 무드 중심 / 매체 규칙 중심 / 둘 다 |
| `sha256` | 64자 소문자 hex | 팩 무결성 해시 (아래 계산법) |
| `name` · `summary` | 문자열 | 사람용 이름·한두 문장 요약 |
| `status` | `draft` \| `candidate` \| `adopted` \| `deprecated` | 진화 상태 |
| `floor` | 객체 | 2절 바닥선 |
| `tokens` | 객체 | 색·타이포·간격·라운드·그림자 |
| `checksums` | 객체 | 팩 폴더 안 `preview.png`·`tokens.css`의 SHA-256 (둘 다 필수) |
| `media_rules` | 객체 | `web` · `card` · `comic` · `column` · `game` 5키 모두 |
| `good_examples` | 배열 | `best/` 기준작과 승격 근거 |
| `anti_patterns` | 배열 | 피할 패턴(실제 사례만) |
| `prompt_slots` | 객체 | 생성 프롬프트 자리표시자 |

선택 필드: `created_at`, `updated_at`, `based_on`, `font_sources`, `evolution`.

### `sha256` 계산법 (고정)

1. `pack.json` 객체에서 `sha256` 키를 뺀다.
2. 키를 사전순 정렬하고 공백 없이 직렬화한 **canonical JSON**(UTF-8, `ensure_ascii=False`, 구분자 `,` `:`)으로 만든다.
3. 그 바이트의 SHA-256을 소문자 hex 64자로 적는다.

```python
q = {k: v for k, v in pack.items() if k != "sha256"}
blob = json.dumps(q, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
pack["sha256"] = hashlib.sha256(blob).hexdigest()
```

`checksums`의 두 값은 그 파일들의 실제 바이트 SHA-256입니다. `scripts/verify_pack.py`가 자기 해시와 파일 해시를 모두 대조합니다.

---

## 4. 유연한 팩 슬롯

### 4.1 `tokens` — 무드 토큰 5종

| 슬롯 | 필수 키 | 내용 |
|---|---|---|
| `color` | `bg`, `surface`, `text`, `text_muted`, `accent`, `accent_text`, `border` (+ `extra` 자유) | `#RRGGBB` / `rgba()` |
| `typography` | `fonts.{sans,serif,mono}`, `scale.{display,headline,body,caption,label}` (+ `title`,`deck`) | 각 단계: `{font, size_px, weight, line_height, letter_spacing_em?}`. `body.size_px ≥ 15`, `caption/label ≥ 12.5` |
| `spacing` | `xs`,`sm`,`md`,`lg`,`xl` (+ `page_gutter`) | px |
| `radius` | `sm`,`md`,`lg` (+ `full`) | px. 직각 무드는 0 |
| `shadow` | `card`, `accent` (+ `hard`,`glow`) | CSS 값 또는 `"none"` |

### 4.2 `tokens.css` ↔ `pack.json` 토큰 매핑 (고정)

`verify_pack.py`가 `tokens.css`의 `:root` 커스텀 프로퍼티와 `pack.json`을 아래 이름으로 1:1 대조합니다.

| pack.json `tokens` | tokens.css 변수 |
|---|---|
| `color.bg` | `--ref-ground` |
| `color.surface` | `--ref-card` |
| `color.extra.fill` | `--ref-fill` |
| `color.text` | `--ref-text` |
| `color.text_muted` | `--ref-quiet` |
| `color.border` (잔선 전용) | `--ref-line` |
| `color.accent` | `--ref-key` |
| `color.accent_text` | `--ref-on-key` |
| `color.extra.status-pass` / `status-pass-bg` | `--ref-status-pass` / `--ref-status-pass-bg` |
| `color.extra.status-info` / `status-info-bg` | `--ref-status-info` / `--ref-status-info-bg` |
| `color.extra.status-warn` / `status-warn-bg` | `--ref-status-warn` / `--ref-status-warn-bg` |
| `radius.sm` / `md` / `lg` / `full` | `--ref-radius-sm` / `-md` / `-lg` / `-full` |
| `spacing.xs…xl` / `page_gutter` | `--ref-space-xs…xl` / `--ref-page-gutter` |
| `typography.fonts.sans` / `serif` / `mono` | `--ref-font-body` / `--ref-font-display` / `--ref-font-mono` |
| `shadow.card` / `accent` | `--ref-shadow-card` / `--ref-shadow-accent` |
| `typography.scale.<단계>.size_px` | `--ref-<단계>-size` |
| `typography.scale.<단계>.weight` | `--ref-<단계>-weight` |
| `typography.scale.<단계>.line_height` | `--ref-<단계>-line-height` |
| `typography.scale.<단계>.letter_spacing_em` | `--ref-<단계>-letter-spacing` |

단계 이름은 `display`, `headline`, `title`, `deck`, `body`, `caption`, `label` 7개입니다. 색은 대소문자·공백을 정규화해 비교하고, 값은 `14` → `14px`, `-0.01` → `-0.01em`, 가중치 `600` → `600`, 줄간격 `1.4` → `1.4`로 씁니다.

### 4.3 `font_sources` — 글꼴 출처 (바이너리 미포함)

배열 원소: `{family, version, license, license_url?, source_url, cdn_url?, note?, files[]}`. `files[]`는 `{url, sha256, weight?, style?, format?, bytes?}`.
- `license`에는 `OFL`(SIL Open Font License)을 적습니다.
- 저장소에는 `.ttf/.woff2`를 커밋하지 않습니다. `verify_pack.py`가 글꼴 바이너리가 저장소에 없는지와 `font_sources` 구조를 확인합니다.

### 4.4 `media_rules` — 매체 5종 (모두 키가 있어야 함)

각 매체 값은 `{applies: bool, summary: string, rules: string[], avoid?: string[]}`.
쓰지 않는 매체는 `applies: false` + `rules: []`로 두고, 어떤 팩으로 대체하는지 `summary`에 적습니다.
`rules`는 기계 검사 힌트를 앞에 둡니다: `"min_font_px.caption>=12.5 — 캡션은 12.5px 이상"`.

### 4.5 `good_examples` — `best/` 기준작

배열 원소: `{path: "best/…png|md|json", sha256, score(0~100), promoted_by: "human"|"score", added_at, note?, supersedes?}`.
새 팩은 `[]`로 시작합니다. 파일은 반드시 `best/` 안에 있고 `sha256`이 그 파일과 일치해야 합니다.

### 4.6 `anti_patterns` — 피할 패턴

원소: `{id, rule, severity: "blocker"|"warn", match_regex?, example_path?, why?, source?}`.
**실제 실패 사례에서만** 추가합니다. `blocker`는 자동 검수 실패(차단), `warn`은 감점·경고.

### 4.7 `prompt_slots` — 생성 프롬프트 자리표시자

표준 이름: `image_style`, `layout`, `headline_tone`, `caption_tone`, `do`, `avoid`. 값은 문자열 또는 문자열 배열이며, 팩 고유 슬롯을 자유롭게 더할 수 있습니다.

---

## 5. 진화 루프 — 상태·승격·버전

### 5.1 상태 전이

```
draft ──(샘플 렌더 완료)──▶ candidate ──(사용자 선택)──▶ adopted ──(새 기준작·구조 변경)──▶ 1.0.1 / 2.0.0 …
                                   └────────(탈락·폐기)──▶ deprecated
```

- `adopted`는 사용자의 명시적 선택으로만 올립니다. `warm-paper-editorial`은 2026-12-28 사용자가 v3 시안 D안을 확정해 `adopted`가 되었습니다.
- 무드별 첫 팩은 하나를 원칙으로 하고, 매체별 팩은 여러 개가 공존할 수 있습니다.

### 5.2 `best/` 승격 규칙

| 승격 경로 | 조건 | 버전 |
|---|---|---|
| **사람 선택** (`promoted_by: "human"`) | 사용자가 "이게 기준작"으로 직접 지정 | 즉시 `best/` 승격, 패치 버전(`1.0.0 → 1.0.1`) + changelog |
| **상위 점수** (`promoted_by: "score"`) | 같은 매체 루브릭 **85점 이상** *그리고* 직전 best 점수보다 높음 *그리고* **사용자 승인 있음** | 위와 동일 |

- 승격된 기준작은 다음 제작의 **실물 앵커**가 됩니다(채점·생성 프롬프트에 참조).
- 이전 기준작은 지우지 않고 `best/_archive/`로 옮기고 `supersedes`에 경로를 남깁니다.
- `evolution.promotion.requires_human_choice`는 스키마에서 `true` 고정 — 자동 승격만으로 취향이 박제되지 않게 합니다.

### 5.3 버전 규칙

| 변경 | 예 | 버전 |
|---|---|---|
| 기준작 승격·토큰 미세 조정·anti_pattern 추가 | `1.0.0 → 1.0.1 → 1.0.2` | 패치(세 번째 자리) |
| 새 요소 추가(토큰 키·매체 규칙 확장, 하위 호환) | `1.0.2 → 1.1.0` | 마이너(가운데 자리) |
| 색·글꼴·레이아웃 방향 변경, 규칙 구조 변경 | `1.1.0 → 2.0.0` | 메이저(첫 자리) |
| 규격 자체 변경 | `schema_version: 1.0 → 1.1` | 별도, 전 팩 마이그레이션 |

- 모든 변경은 `evolution.changelog[]`에 `{version, date, note, by}`로 남깁니다.
- 한 번 `adopted`가 된 팩은 **기존 버전을 덮어쓰지 않습니다**. 새 버전은 새 `version`으로만 올라갑니다.

---

## 6. `artifact-gate` 영수증 기록 (`reference_pack`)

`artifact-gate`의 `receipt.json` v1.0에는 스키마 변경 없이 끼워 넣는 `extensions` 슬롯이 있습니다(`extensionResult` = `{status, message, details, plugin_version?}`). 레퍼런스 팩은 여기에 `reference_pack` 키로 기록합니다.

```json
"extensions": {
  "reference_pack": {
    "status": "PASS",
    "plugin_version": null,
    "message": "reference pack warm-paper-editorial@1.0.0 (sha256 18f72a37…) — floor 10/10, 팩 해시 일치",
    "details": {
      "id": "warm-paper-editorial",
      "version": "1.0.0",
      "kind": "mood",
      "sha256": "18f72a37935fa9aeb11ec6e498b0de843370abdc06b58aadccd1111e55422394",
      "pack_sha_match": true,
      "floor_checks": {
        "min_font_px": true,
        "contrast_aa": true,
        "overlap_count": 0,
        "broken_links": 0,
        "min_touch_target_px": 44,
        "horizontal_overflow": false
      },
      "applied_to": ["ai-agent-news"]
    }
  }
}
```

- `status`: 바닥선·해시가 모두 통과하면 `PASS`, 팩이 없으면 `SKIPPED`, 어기면 `FAIL`.
- 영수증의 최상위 `status`는 4칸(`files·url·freshness·delivery`)만으로 계산하고 `extensions`는 영향을 주지 않습니다(v1 규격 그대로).

---

## 7. 적용 방법 (요약)

```css
/* 방법 A — 프로젝트 CSS 맨 위에 팩의 tokens.css 내용(:root + @font-face + 유틸리티)을 그대로 복사한다.
   styles.css 주석에 참조(reference-pack@1.0.0 · tokens.css sha256)를 남긴다. (배포 파일 목록을 고르는 Pages 구조에서 안전)
   방법 B — 버전을 고정한 jsDelivr CDN에서 불러온다:
@import url("https://cdn.jsdelivr.net/gh/Daegu-Agent-Crew/reference-pack@<커밋 또는 태그>/packs/warm-paper-editorial/tokens.css");
   (pack.json을 읽어 적용하는 빌드 도구는 pack.json.checksums.tokens.css 로 받은 파일을 대조한다) */
```

```html
<!-- 2) Hahmlet(명조 제목·핵심 숫자)은 HTML head의 Google Fonts 링크 한 줄로 -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@400..900&display=swap" rel="stylesheet">
```

- 적용한 제작물은 루트에 `reference-pack.lock.json`을 두고 `pack_json_sha256`·`tokens_css_sha256`·`preview_sha256`·버전을 고정하는 것을 권합니다(예: ai-agent-news 시범 적용).
- 페이지가 GitHub Pages처럼 배포 때 파일 목록을 골라 담는 구조라면, `tokens.css`를 스타일시트에 복사하고 그 사실(SHA-256)을 주석·lock에 남깁니다.

---

## 8. 검증 (CI)

```bash
python3 scripts/verify_pack.py                       # packs/ 전체 검사 (사람용 출력)
python3 scripts/verify_pack.py --json                # 기계용 JSON
python3 scripts/verify_pack.py packs/warm-paper-editorial
python3 -m unittest discover -s tests -v             # 단위·회귀 테스트
```

`verify_pack.py`는 Python 3.9+ 표준 라이브러리만으로:

1. **schema** — 스키마 필수 필드·형식·하한(바닥선) — 스키마가 허용하는 키워드 부분집합 `$ref` `allOf` `oneOf` `type` `required` `properties` `additionalProperties` `propertyNames` `enum` `const` `pattern` `minimum/maximum/multipleOf` `min/maxLength` `min/maxItems` `format(date/date-time)`을 검사
2. **sha256** — `pack.json` 자기 해시
3. **checksums** — `preview.png`·`tokens.css` 실제 파일 SHA-256, `preview.png` PNG 서명·크기(840×1680)
4. **tokens.css** — 4.2 매핑 57개 토큰 1:1 일치
5. **contrast** — 25쌍 WCAG AA 계산(일반 4.5:1 · 큰 글자 3:1 · UI 3:1)
6. **floor** — 타입 스케일이 `floor.min_font_px` 이상인지
7. **fonts** — Pretendard 400~800 `@font-face` 5굵기 · Hahmlet 안내 · `font_sources` 구조

CI(`.github/workflows/ci.yml`)는 Python 3.11·3.12에서 `verify_pack.py`와 `unittest`를 돌립니다.

---

## 9. 채택된 첫 팩 — `warm-paper-editorial@1.0.0`

| 항목 | 값 |
|---|---|
| 무드 | 웜 페이퍼 시트 (미색 종이 · 명조 제목 · 무테두리·무그림자) |
| 표면 | 바닥 `#F6F3EC` · 카드 `#FFFEFB` · fill `#EFEAE0` |
| 글자 | 본문 `#201D18` · quiet `#635D53` |
| 포인트 | 올리브 `#4F5527`(키·PASS) · 딥 그린 `#0E4335`(정보) · 테라코타 `#8A4423`(주의) |
| 글꼴 | 본문 Pretendard(400~800) · 제목·핵심 숫자 Hahmlet(700, variable 400~900) |
| 라운드 | 20px 카드 · 14px 행·입력 · 28px 시트 · 999px 알약 |
| 대비 실측 | 최소 일반 5.44:1(quiet on fill) · 최소 큰 글자 14.01:1 · 최소 UI 5.79:1 |
| 글자 하한 | 본문 15px · 캡션/라벨 12.5px |
| 미리보기 | `preview.png` 840×1680 (`D_warm_sheet.png` 사본 · sha256 `9d861f57…`) |

상세 토큰·매체 규칙은 [`packs/warm-paper-editorial/pack.json`](./packs/warm-paper-editorial/pack.json), 적용법은 [`packs/warm-paper-editorial/README.md`](./packs/warm-paper-editorial/README.md).

---

## 10. 매체별 팩 3종 (2026-12-31 · candidate)

같은 스키마·바닥선·검증기(`verify_pack.py`)를 그대로 쓰면서 매체별로 tokens·media_rules·anti_patterns·prompt_slots만 갈아 끼운 첫 매체별 팩들입니다. 셋 다 `kind: "media"`, `version: "1.0.0"`, `status: "candidate"`이며 사용자 채택 전까지 `adopted`로 올리지 않습니다.

| 팩 | 매체 | 기준 저장소·자료 | 핵심 | 대비 실측 (일반 / 큰 글자 / UI) | preview |
|---|---|---|---|---|---|
| [`weekly-card`](./packs/weekly-card/) | 주간 활동 카드 1장 | `agent-weekly-card` 2026-12-30 카드 SVG·근거 노트 | 바닥 `#0D1730`·블록 `#173650`/`#30334D`/`#1C2C48`·teal/amber/lavender, 1장 요약(헤더·번호 블록 3개·근거 문장·발행일), 자가복제·미확인 뭉갬 안티패턴 | 7.14:1 / 12.5:1 / 7.56:1 | 840×1680 |
| [`column-sharp`](./packs/column-sharp/) | 칼럼·리서치 글쓰기 | `columnist-curator-agent` 전속 칼럼니스트 헌법·프리셋·발행 글 4편 | 종이 `#F7F5EF`·잉크 `#141414`·테라코타 `#B3261E`, Hahmlet 제목 + 본문 16px·줄간격 1.8, 첫 주장·현장 실패담·반론·금지 구문(`가 아니라`) 안티패턴 | 5.39:1 / 15.18:1 / 5.39:1 | 840×1680 |
| [`game-botw`](./packs/game-botw/) | 웹·3D 게임 HUD | `game-studio-infra` `skills/style-packs/zelda-botw`·`qa-thresholds.json`·`mobile-ux-checklist.md` | 봇와이드 팔레트 7색·조명·안개·카메라·QA 수치를 `color.extra`·`prompt_slots`에 고정(읽기 전용 `--game-*`), 어두운 HUD 크롬 `#101C19`/`#172A25`/`#A8D26D`, 하드코딩 금지 안티패턴 | 6.9:1 / 11.39:1 / 6.9:1 | 840×1680 |

- 셋 다 `tokens.css`의 `--ref-*` 토큰 57/57이 `pack.json`과 일치하고, `preview.png` 840×1680·Pretendard 400~800 `@font-face`·Hahmlet 안내·글꼴 바이너리 미포함 검사를 통과합니다.
- 매체별 팩은 `checksums`에 `preview.png`·`tokens.css`와 함께 `SHA256SUMS`(두 파일의 sha256sum 목록)를 넣습니다.
- 각 팩의 `anti/` 폴더에 규칙의 근거가 된 실제 실패 사례를 두었습니다: `weekly-card/anti/self-clone-20261230.md`·`anti/unverified-as-zero-20261221-30.md`, `column-sharp/anti/contrast-phrase-violations.md`, `game-botw/anti/hardcoded-colors.md`.
- 쓰지 않는 매체의 `media_rules`는 `applies: false`+`rules: []`로 두고, 어떤 팩으로 대체하는지 `summary`에 적습니다(예: `weekly-card`의 `column` → `column-sharp`, `game-botw`의 `web` → `warm-paper-editorial`).
