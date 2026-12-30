# 📦 reference-pack

대구루 제작물 전체에 공용으로 쓰는 **레퍼런스 팩**과 그 검증기입니다. "탄탄하면서도 유연한" 3층 구조로:

1. **고정 바닥선(floor)** — 글자 최소 크기(본문 15px·캡션/라벨 12.5px) · WCAG AA 대비(4.5:1 / 3:1) · 겹침 0 · 깨진 링크 0 · 터치 44px · 가로 넘침 0. 스키마가 하한을 기계적으로 강제합니다.
2. **교체형 팩** — 무드·매체별 토큰(`tokens.css` + `pack.json`), 매체 규칙, 기준작(`best/`), 안티패턴, 생성 프롬프트 슬롯. 폴더 하나(`packs/<id>/`)로 갈아 끼웁니다.
3. **진화 루프** — 사람이 고른 기준작을 `best/`로 승격, 시맨틱 버전(`1.0.0 → 1.0.1 → 2.0.0`), `changelog`. `artifact-gate` 영수증의 `extensions.reference_pack`에 기록합니다.

## 팩 목록 (무드 1 + 매체 3)

| 팩 | 상태 | 무드·매체 | 미리보기 |
|---|---|---|---|
| [`warm-paper-editorial@1.0.0`](./packs/warm-paper-editorial/) | **adopted** (2026-12-28 사용자 확정 · D안 웜 페이퍼 시트) | 미색 종이 `#F6F3EC` · 카드 `#FFFEFB` · fill `#EFEAE0` · 올리브/딥 그린/테라코타 상태 포인트 · **Pretendard 본문 + Hahmlet 제목·핵심 숫자** · 무테두리·무그림자 · 라운드 20/14/999 | `packs/warm-paper-editorial/preview.png` (840×1680) |
| [`weekly-card@1.0.0`](./packs/weekly-card/) | **candidate** (매체 · 주간 활동 카드) | 바닥 `#0D1730` · 블록 `#173650`/`#30334D`/`#1C2C48` · teal `#61DDC9`·amber `#FFD378`·lavender `#BDAFFF` · Pretendard ExtraBold · 1장 요약(헤더·번호 블록 3개·근거 문장·발행일) · 자가복제·미확인 뭉갬 안티패턴 | `packs/weekly-card/preview.png` (840×1680) |
| [`column-sharp@1.0.0`](./packs/column-sharp/) | **candidate** (매체 · 칼럼·리서치 글쓰기) | 종이 `#F7F5EF` · 잉크 `#141414` · 테라코타 `#B3261E` · **Hahmlet 28px 제목 + Pretendard 16px·줄간격 1.8** · 첫 주장·현장 실패담·반론·금지 구문(`가 아니라`) 안티패턴 | `packs/column-sharp/preview.png` (840×1680) |
| [`game-botw@1.0.0`](./packs/game-botw/) | **candidate** (매체 · 웹·3D 게임 HUD) | 봇와이드(zelda-botw) 팔레트 7색·조명·안개·카메라·QA 바닥선 · 어두운 HUD 크롬 `#101C19`/`#172A25`/`#A8D26D` · 본문 15px·터치 44px·하드코딩 금지 안티패턴 | `packs/game-botw/preview.png` (840×1680) |

## 저장소 구조

```
reference-pack/
├── SPEC.md                                 3층 구조·토큰 매핑·진화 규칙·영수증 규격
├── schemas/reference-pack.schema.json      JSON Schema Draft 2020-12
├── packs/warm-paper-editorial/             무드 팩 (adopted)
│   ├── pack.json                           팩 본체 (status: adopted, version: 1.0.0)
│   ├── tokens.css                          CSS Custom Properties(--ref-*) + @font-face + 유틸리티
│   ├── preview.png                         대표 미리보기 (D_warm_sheet.png 사본)
│   └── README.md                           적용법
├── packs/weekly-card/                      매체 팩 (candidate) — 주간 활동 카드
│   ├── pack.json · tokens.css · preview.png · README.md · SHA256SUMS
│   └── anti/                               self-clone-20261230.md · unverified-as-zero-20261221-30.md
├── packs/column-sharp/                     매체 팩 (candidate) — 칼럼·리서치
│   ├── pack.json · tokens.css · preview.png · README.md · SHA256SUMS
│   └── anti/contrast-phrase-violations.md
├── packs/game-botw/                        매체 팩 (candidate) — 웹·3D 게임 HUD
│   ├── pack.json · tokens.css · preview.png · README.md · SHA256SUMS
│   └── anti/hardcoded-colors.md
├── scripts/verify_pack.py                  검증기 (Python 3.9+ 표준 라이브러리만)
├── tests/test_verify_pack.py               단위·회귀 테스트 (unittest)
└── .github/workflows/ci.yml                Python 3.11·3.12 CI
```

글꼴 바이너리는 저장소에 넣지 않습니다. `pack.json`의 `font_sources`에 공식 출처·버전·SIL OFL 1.1 라이선스·CDN 주소·SHA-256을 적었습니다 (Pretendard v1.3.9 5굵기 static woff2 · Hahmlet variable 400–900).

## 검증

```bash
python3 scripts/verify_pack.py            # packs/ 전체 — schema·sha256·checksums·tokens.css·대비·floor·fonts
python3 scripts/verify_pack.py --json
python3 -m unittest discover -s tests -v
```

`verify_pack.py`가 실제로 보는 것:

- `pack.json`이 스키마의 필수 필드·형식·하한(바닥선)을 지키는지 (Draft 2020-12 부분집합 검증기 내장)
- `pack.json` 자기 해시(`sha256` 키를 뺀 canonical JSON의 SHA-256) 일치
- `checksums`의 `preview.png`·`tokens.css`(매체 팩은 `SHA256SUMS`도) 실제 파일 SHA-256 대조 (preview는 PNG 서명·크기 840×1680)
- `tokens.css`의 57개 `--ref-*` 토큰이 `pack.json`과 1:1 일치
- WCAG AA 대비 25쌍 계산 — 팩별 최소(일반 / 큰 글자 / UI):
  - `warm-paper-editorial` **5.44:1** / **14.01:1** / **5.79:1**
  - `weekly-card` **7.14:1** / **12.5:1** / **7.56:1**
  - `column-sharp` **5.39:1** / **15.18:1** / **5.39:1**
  - `game-botw` **6.9:1** / **11.39:1** / **6.9:1**
- 타입 스케일이 `floor.min_font_px`(본문 15 / 캡션·라벨 12.5) 이상인지 (단 `column-sharp` 본문은 자체적으로 16px로 올렸다)
- Pretendard 400~800 `@font-face` 5굵기·Hahmlet 안내·`font_sources` 구조, 글꼴 바이너리 미포함
- 현재 **4/4 팩 통과** (`python3 scripts/verify_pack.py`), `unittest` 전체 통과

## 적용 예

```css
/* styles.css 맨 위에 tokens.css의 :root·@font-face·유틸리티를 붙이고, 주석에 버전·sha256을 남긴다 */
```

```html
<link href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@400..900&display=swap" rel="stylesheet">
```

첫 시범 적용은 `Daegu-Agent-Crew/ai-agent-news`(SPA `index.html` + `styles.css`)에서 했습니다. 규격 전문은 [`SPEC.md`](./SPEC.md)를 보세요.
