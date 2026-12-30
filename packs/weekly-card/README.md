# weekly-card — 위클리 카드 나이트 (v1.0.0 · candidate)

주간 활동 카드(1080×1350 1장 요약)용 **매체 팩**입니다. `Daegu-Agent-Crew/agent-weekly-card`가 2026-12-30에 발행한 카드의 팔레트(바닥 `#0D1730`, 블록 `#173650`·`#30334D`·`#1C2C48`, 포인트 teal `#61DDC9`·amber `#FFD378`·lavender `#BDAFFF`)와 1장 요약 레이아웃을 토큰·규칙으로 옮겼고, 실제 실패 사례(직전 카드 레이아웃 자가복제, 미확인 지표 뭉갬)를 안티패턴으로 담았습니다. `status: candidate` — 사용자가 채택하면 `adopted`로 올립니다.

| 파일 | 무엇 |
|---|---|
| [`pack.json`](./pack.json) | 팩 본체 — 토큰·바닥선·매체 규칙·안티패턴·체크섬·글꼴 출처 |
| [`tokens.css`](./tokens.css) | CSS Custom Properties(`--ref-*`) + Pretendard `@font-face` + 유틸리티 |
| [`preview.png`](./preview.png) | 대표 미리보기 840×1680 (2026-12-30 카드를 본뜬 예시 렌더) |
| [`SHA256SUMS`](./SHA256SUMS) | `preview.png`·`tokens.css` sha256sum 목록 |
| [`anti/self-clone-20261230.md`](./anti/self-clone-20261230.md) | 레이아웃 자가복제 실패 사례(12-27·28·30 같은 rect 좌표) |
| [`anti/unverified-as-zero-20261221-30.md`](./anti/unverified-as-zero-20261221-30.md) | '성과 근거 확인 불가' 한 줄 뭉갬 실패 사례 |

- `pack.json` sha256: `e8c8a8e4905cb1200fe0cf77b0344dcb5d93053dfe5ae2c8737e4d2a73e452ef`
- `tokens.css` sha256: `431c34aa4ec4a3960e42f6220f69e8379c1325de915e36042feb8fed4425785d`
- `preview.png` sha256: `173c77f38c71f9606821f45f1600b8d7b6599d18e3cb28607fe4fd452942c058`
- `SHA256SUMS` sha256: `cec1b4e0ffedd89d36f913729e08461d91da853c9803d5624d44e7b046be461b`

> 위 값은 `python3 scripts/verify_pack.py packs/weekly-card`가 실제 파일과 대조합니다. `pack.json`을 고치면 `sha256`(자기 해시)과 `checksums`(파일 해시), `SHA256SUMS`를 함께 다시 계산해야 합니다.

## 적용법

### 1) CSS

- **복사 적용 (권장)**: `tokens.css`의 `:root` · `@font-face` · 유틸리티를 프로젝트 스타일시트 맨 위에 붙입니다.
- 또는 버전을 고정한 jsDelivr CDN에서 `@import` 합니다:
  `https://cdn.jsdelivr.net/gh/Daegu-Agent-Crew/reference-pack@<커밋>/packs/weekly-card/tokens.css`
- 적용한 프로젝트 루트에는 `reference-pack.lock.json`을 두고 팩 버전·`pack.json` sha256·`tokens.css` sha256·`preview.png` sha256을 남기는 것을 권합니다.

### 2) 글꼴 (바이너리는 저장소에 없다)

- **Pretendard 400/500/600/700/800** — `tokens.css`의 `@font-face`가 jsDelivr 공식 GitHub CDN(`orioncactus/pretendard@v1.3.9`)에서 정적 woff2를 로드합니다. 이 팩의 모든 타입 단계는 sans(Pretendard)입니다.
- **Hahmlet** — `--ref-font-display` 슬롯(선택)으로 남겨 둡니다. 명조 인용이 필요할 때만 HTML `<head>`에 Google Fonts 링크 한 줄을 넣습니다:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@400..900&display=swap" rel="stylesheet">
```

- 합성 볼드를 막기 위해 전역에 `* { font-synthesis: none; }`를 둡니다.

### 3) 핵심 토큰

| 변수 | 값 | 쓰임 |
|---|---|---|
| `--ref-ground` | `#0D1730` | 카드 바닥(깊은 남색) |
| `--ref-card` | `#173650` | 블록 01·HUD 표면 |
| `--ref-fill` | `#1C2C48` | 블록 03·보조 타일 |
| `--ref-text` | `#FFFFFF` | 제목·본문 |
| `--ref-quiet` | `#B5C7E2` | 날짜·부제·캡션 |
| `--ref-key` / `--ref-on-key` | `#61DDC9` / `#0D1730` | teal 포인트(01 라벨·테두리·핵심 버튼) |
| `--ref-status-pass` / `-bg` | `#61DDC9` / `#173650` | PASS·teal 블록 |
| `--ref-status-info` / `-bg` | `#FFD378` / `#30334D` | amber 블록 02·링크 |
| `--ref-status-warn` / `-bg` | `#FFB199` / `#3D2230` | 주의·미확인 표시 |
| `--card-lavender` (`color.extra.lavender`) | `#BDAFFF` | 블록 03 라벨 |
| `--ref-radius-md` / `sm` / `lg` / `full` | `26px` / `16px` / `32px` / `999px` | 블록 / 타일 / 시트 / 알약 |
| `--ref-font-body` | `'Pretendard', …` | 제목·본문·라벨 전부 |
| `--ref-font-display` | `'Hahmlet', 'Pretendard', Georgia, serif` | 선택(명조 인용) |
| `--ref-display-size` / `headline` / `body` / `caption` | `40px` / `26px` / `15px` / `13px` | ExtraBold 800 / 800 / 400 / 400 |

### 4) 카드 1장 규격 (1장 요약 레이아웃)

1. **헤더** — eyebrow `DAEGU AGENT CREW / ACTIVITY CARD`, 제목 `주간 활동 카드`, 오른쪽에 기간(`12.29—12.30`), 아래 한 줄 부제(직전 발행일 이후~기준 시각).
2. **번호 블록 3개** — `01 사실(콘텐츠)` · `02 수익(지표)` · `03 확인한 근거`. 각 블록은 라벨 + 사실 한 줄 제목 + 근거·한계 한 줄.
3. **근거 문장** — 원격 main 커밋·병합 PR·공개 파일 링크·확인 시각·SHA-256 중 최소 2개를 적습니다.
4. **푸터** — `대구루가 정리했습니다` + `발행 YYYY-MM-DD`.
5. 원본 캔버스는 1080×1350(4:5). 390px 폭으로 줄여도 캡션·라벨이 12.5px 이상이 되게 원본에서 캡션 35px 이상을 씁니다.

### 5) 하지 말 것

- 직전 카드 SVG 레이아웃을 **그대로 복사하지 않습니다**(12-27·28·30 세 카드가 rect 좌표까지 같았습니다 — `anti/self-clone-20261230.md`).
- 미확인 지표를 0으로 쓰거나 **'성과 근거 확인 불가' 한 줄**로 뭉뚱그리지 않습니다 — 항목별 `미확인`.
- 근거 없는 숫자·채도 높은 원색 배지·블록 4개 이상.

## 검증

```bash
python3 scripts/verify_pack.py packs/weekly-card
```

실측: 스키마 통과 · 토큰 57/57 일치 · 대비 25쌍 통과(최소 일반 **7.14:1** warn on card · 최소 큰 글자 **12.5:1** · 최소 UI **7.56:1**) · floor 본문 15px·캡션 13px·라벨 12.5px · `preview.png` 840×1680 SHA-256 일치 · Pretendard 5굵기 `@font-face` 확인.

## 쓰임새

- `agent-weekly-card`의 주간 활동 카드(주 3회)와 카드 목록 페이지(index).
- 그림책·만화(`comic`), 칼럼(`column` — `column-sharp`), 게임(`game` — `game-botw`)에는 쓰지 않습니다.
