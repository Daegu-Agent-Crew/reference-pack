# warm-paper-editorial — 웜 페이퍼 에디토리얼 (v1.0.0 · adopted)

미색 종이 바닥(`#F6F3EC`)에 카드(`#FFFEFB`)와 fill(`#EFEAE0`)을 얹고, **Hahmlet** 명조 제목·핵심 숫자와 **Pretendard** 본문, 무테두리·무그림자·20/14/999 라운드로 정리한 에디토리얼 무드입니다. 2026-12-28 사용자가 v3 시안 4안 중 **D · 웜 페이퍼 시트**를 확정해 첫 공용 팩으로 채택했습니다.

| 파일 | 무엇 |
|---|---|
| [`pack.json`](./pack.json) | 팩 본체 — 토큰·바닥선·매체 규칙·체크섬·글꼴 출처 (스키마 Draft 2020-12) |
| [`tokens.css`](./tokens.css) | CSS Custom Properties(`--ref-*`) 구현 + Pretendard `@font-face` + 유틸리티 클래스 |
| [`preview.png`](./preview.png) | 대표 미리보기 840×1680 (제작물 보드 상세 시트, `D_warm_sheet.png` 사본) |

- `pack.json` sha256: `18f72a37935fa9aeb11ec6e498b0de843370abdc06b58aadccd1111e55422394`
- `tokens.css` sha256: `c9e673df6d87d302fc167baf5d72ffbd0e74d2e98bc569e1ed5c8ed694fe8d0a`
- `preview.png` sha256: `9d861f5761e40a7b07950cd8f33c08014b593ec300b164a288028a21457bf891`

> 위 값은 `python3 scripts/verify_pack.py packs/warm-paper-editorial`이 실제 파일과 대조합니다. `pack.json`을 고치면 `sha256`(자기 해시)과 `checksums`(파일 해시)를 함께 다시 계산해야 합니다.

## 적용법

### 1) CSS

- **복사 적용 (권장)**: `tokens.css`의 `:root` · `@font-face` · 유틸리티를 프로젝트 스타일시트 맨 위에 붙입니다.
- 또는 버전을 고정한 jsDelivr CDN에서 `@import` 합니다:
  `https://cdn.jsdelivr.net/gh/Daegu-Agent-Crew/reference-pack@<커밋>/packs/warm-paper-editorial/tokens.css`
- 적용한 프로젝트 루트에는 `reference-pack.lock.json`을 두고 팩 버전·`pack.json` sha256·`tokens.css` sha256·`preview.png` sha256을 남기는 것을 권합니다.

### 2) 글꼴 (바이너리는 저장소에 없다)

- **Pretendard 400/500/600/700/800** — `tokens.css`의 `@font-face`가 jsDelivr 공식 GitHub CDN(`orioncactus/pretendard@v1.3.9`)에서 정적 woff2를 로드합니다.
- **Hahmlet** — HTML `<head>`에 Google Fonts 링크 한 줄을 넣습니다:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@400..900&display=swap" rel="stylesheet">
```

- 합성 볼드를 막기 위해 전역에 `* { font-synthesis: none; }`를 둡니다.
- 글꼴 버전·라이선스(SIL OFL 1.1)·CDN URL·파일 SHA-256은 `pack.json`의 `font_sources`에 있습니다.

### 3) 핵심 토큰

| 변수 | 값 | 쓰임 |
|---|---|---|
| `--ref-ground` | `#F6F3EC` | 페이지 바닥 |
| `--ref-card` | `#FFFEFB` | 카드·패널·상단바 |
| `--ref-fill` | `#EFEAE0` | 안쪽 타일·행·입력·보조 버튼 |
| `--ref-text` | `#201D18` | 본문·제목 |
| `--ref-quiet` | `#635D53` | 캡션·출처·주석 |
| `--ref-key` / `--ref-on-key` | `#4F5527` / `#FFFEFB` | 핵심 버튼·포인트(올리브) |
| `--ref-status-pass` / `-bg` | `#4F5527` / `#EFEAE0` | PASS 태그 |
| `--ref-status-info` / `-bg` | `#0E4335` / `#E2EEE6` | 정보·진행 태그(딥 그린) |
| `--ref-status-warn` / `-bg` | `#8A4423` / `#F5E4D8` | 주의 태그(테라코타) |
| `--ref-radius-md` / `sm` / `full` | `20px` / `14px` / `999px` | 카드 / 행·입력 / 알약 |
| `--ref-font-body` | `'Pretendard', …` | 본문·라벨 |
| `--ref-font-display` | `'Hahmlet', 'Pretendard', Georgia, serif` | 제목·핵심 숫자 |

### 4) 하지 말 것

- 카드·입력·행에 **테두리**나 **그림자**를 넣지 않습니다(표면색 차이로만 구분).
- **그라데이션**을 쓰지 않습니다.
- `font-synthesis`로 굵기를 지어내지 않습니다.
- 캡션·라벨을 12.5px 아래로, 본문을 15px 아래로 낮추지 않습니다.
- `quiet(#635D53)`를 `fill(#EFEAE0)` 위 12.5px로 쓰면 5.44:1 — 통과하지만 이 팩의 최소 일반 대비선입니다(더 낮추지 않습니다).

## 검증

```bash
python3 scripts/verify_pack.py packs/warm-paper-editorial
```

실측: 토큰 57/57 일치 · 대비 25쌍 통과(최소 일반 5.44:1 · 최소 큰 글자 14.01:1 · 최소 UI 5.79:1) · `preview.png` 840×1680 SHA-256 일치 · Pretendard 5굵기 `@font-face` 확인.

## 쓰임새

- 뉴스 아카이브·칼럼·주간 시트·공유 카드의 기본 무드.
- 그림책·만화(`comic`)와 게임 HUD(`game`)에는 쓰지 않습니다(매체별 팩으로 대체).
- 첫 시범 적용: `Daegu-Agent-Crew/ai-agent-news` (SPA `index.html` + `styles.css`).
