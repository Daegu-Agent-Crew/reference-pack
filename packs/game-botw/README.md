# game-botw — 봇와이드 오픈에어 HUD (v1.0.0 · candidate)

웹·3D 게임 HUD·타이틀·결과 화면용 **매체 팩**입니다. `Daegu-Agent-Crew/game-studio-infra`의 `skills/style-packs/zelda-botw/` 스타일 팩(팔레트 7색·조명·안개·카메라·QA 임계값) 수치를 그대로 옮겨 `color.extra`와 `prompt_slots`에 고정하고, 어두운 UI 크롬(`#101C19`·`#172A25`·`#A8D26D`) 위에서 HUD가 AA 대비·최소 글자·44px 터치로 읽히게 하는 토큰을 정의했습니다. `lanebound-3d`가 색을 코드에 하드코딩하던 실제 실패를 안티패턴으로 담았습니다. `status: candidate` — 사용자가 채택하면 `adopted`로 올립니다.

| 파일 | 무엇 |
|---|---|
| [`pack.json`](./pack.json) | 팩 본체 — 토큰·바닥선·매체 규칙·안티패턴·글꼴 출처 |
| [`tokens.css`](./tokens.css) | CSS Custom Properties(`--ref-*` + 읽기 전용 `--game-*` 팔레트) + Pretendard `@font-face` + 유틸리티 |
| [`preview.png`](./preview.png) | 대표 미리보기 840×1680 (봇와이드 팔레트 밴드·HUD 목·조명/QA 바닥선 예시 렌더) |
| [`SHA256SUMS`](./SHA256SUMS) | `preview.png`·`tokens.css` sha256sum 목록 |
| [`anti/hardcoded-colors.md`](./anti/hardcoded-colors.md) | lanebound-3d hex 색 138개·토큰 참조 0회 실측 |

- `pack.json` sha256: `0fdfab212237d703dd81c1ad76e804e3e44d2aad949ec0a52d4de5fa841e28ae`
- `tokens.css` sha256: `807e81c8ab52f549f90b866ef003375a1ac750cd0c49584b15a1e68cf64b687e`
- `preview.png` sha256: `73e9a337499e8aed1ff6eca0b1f36a9ba6c7126a3628e39006b8e2337afd8b7f`
- `SHA256SUMS` sha256: `f783d57200b6455758dadf285e8a7ab37b4419d79653d8436368be2e61763402`

> 위 값은 `python3 scripts/verify_pack.py packs/game-botw`가 실제 파일과 대조합니다. `pack.json`을 고치면 `sha256`(자기 해시)과 `checksums`(파일 해시), `SHA256SUMS`를 함께 다시 계산해야 합니다.

## 적용법

### 1) CSS

- **복사 적용 (권장)**: `tokens.css`의 `:root` · `@font-face` · 유틸리티를 프로젝트 스타일시트 맨 위에 붙입니다.
- 또는 버전을 고정한 jsDelivr CDN에서 `@import` 합니다:
  `https://cdn.jsdelivr.net/gh/Daegu-Agent-Crew/reference-pack@<커밋>/packs/game-botw/tokens.css`
- 적용한 프로젝트 루트에는 `reference-pack.lock.json`을 두고 팩 버전·`pack.json` sha256·`tokens.css` sha256·`preview.png` sha256을 남기는 것을 권합니다.

### 2) 글꼴 (바이너리는 저장소에 없다)

- **Pretendard 400/500/600/700/800** — HUD·타이틀 전체(sans). `tokens.css`의 `@font-face`가 jsDelivr 공식 GitHub CDN(`orioncactus/pretendard@v1.3.9`)에서 정적 woff2를 로드합니다.
- **Hahmlet** — `--ref-font-display` 슬롯(선택, 타이틀 로고·인용). 필요할 때만 HTML `<head>`에 Google Fonts 링크 한 줄을 넣습니다:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@400..900&display=swap" rel="stylesheet">
```

- 합성 볼드를 막기 위해 전역에 `* { font-synthesis: none; }`를 둡니다.

### 3) 핵심 토큰 (HUD 크롬)

| 변수 | 값 | 쓰임 |
|---|---|---|
| `--ref-ground` | `#101C19` | 게임 밖 바탕·HUD 바닥 |
| `--ref-card` | `#172A25` | HUD 패널·버튼 바탕 |
| `--ref-fill` | `#1F3831` | 안쪽 타일·열린 패널 |
| `--ref-text` | `#F2F5E8` | HUD 본문·숫자 |
| `--ref-quiet` | `#B4C6B8` | HUD 라벨·캡션 |
| `--ref-key` / `--ref-on-key` | `#A8D26D` / `#10201A` | 라임 포인트(강조·포커스) |
| `--ref-status-pass` / `-bg` | `#9BD07A` / `#1E3A2B` | 안전·성공 |
| `--ref-status-info` / `-bg` | `#9AD4E0` / `#17333B` | 정보·쿨다운 |
| `--ref-status-warn` / `-bg` | `#F2B36B` / `#3A2A17` | 경고·피해 |
| `--ref-radius-md` / `sm` / `lg` / `full` | `10px` / `6px` / `16px` / `999px` | HUD 패널 / 타일 / 시트 / 알약 |
| `--ref-shadow-card` | `0 8px 24px rgba(0, 0, 0, 0.4)` | HUD 패널 그림자 |
| `--ref-font-body` | `'Pretendard', …` | HUD 전체(sans) |
| `--ref-body-size` / `caption` / `label` | `15px` / `12.5px` / `12.5px` | floor 하한 |

### 4) 봇와이드 아트 팔레트·조명 바닥선 (원본 보존)

`game-studio-infra` `skills/style-packs/zelda-botw/assets/tokens.json`(스타일 팩 `zelda-botw`, 검증 81.7점)에서 옮긴 값입니다. `pack.json` `color.extra`와 `prompt_slots`에 그대로 있고, `tokens.css`에는 읽기 전용 `--game-*` 변수로 둡니다(HUD 글자에 직접 쓰지 않습니다).

| 역할 | hex | | 수치 |
|---|---|---|---|
| sky | `#84a8b1` | | key azimuth `315°` · cel bands `4` |
| foliage | `#aac982` | | rim strength `0.537` · shadow softness `0.575` |
| terrain | `#86ad8d` | | bloom threshold `0.709` · bloom strength `0.325` · contrast `0.396` |
| accent | `#83ad53` | | haze `#a1bbb4` · strength `0.1868` · horizon ratio `0.3674` |
| highlight | `#d9e4c9` | | FOV `70°` · offset `(0, 1.7, 4.5)` · pitch `-8°` |
| shadow | `#647970` | | subject screen ratio `0.18` · layers far `.085` / mid `.171` / near `.218` |
| haze | `#a4aa94` | | UI accent `#83ad53` · safe margin `0.035` · HUD area `0.0231` |

- **그림자**는 `#647970` 쪽으로 기울이고 **순수 검정 `#000000` 금지**, **하이라이트**는 `#d9e4c9`에서 멈추고 **순수 흰색 `#ffffff` 금지**, **검은 외곽선 금지**(실루엣은 명도와 안개로 구분), 평균 채도 `0.23`·전역 채도 부스트 금지.
- **QA 임계값** (`qa-thresholds.json`): `maxPaletteDeltaE ≤ 10` · `maxPaletteDeltaEP90 ≤ 15` · `maxRegionDeltaE ≤ 13` · `maxAccentDeltaE ≤ 18` · `maxLuminanceDelta ≤ 8` · `maxSaturationDelta ≤ 0.07` · `maxHistogramL1 ≤ 0.5` · `contrastRatioRange 0.55~1.85` · `maxConsoleErrors 0` · `maxDrawCalls 100`.
- **세로 9:16 모바일**(최소 360×640, 기준 390×844): 상단 HUD는 safe-area 안쪽, 하단 20%는 엄지 조작 영역, 우상단 재시작/일시정지 44px 버튼 1개, HUD `pointer-events:none`·버튼만 `auto`, 색만으로 상태 구분 금지(길이·숫자·라벨 병기).

### 5) 하지 말 것

- **색·수치 하드코딩 금지** — `lanebound-3d` `src/`에 hex 색 리터럴이 138개(5개 파일), `tokens.json` 참조 0회였습니다(`anti/hardcoded-colors.md`). 색·조명·안개는 이 팩 `prompt_slots` 또는 style pack 토큰에서 읽습니다.
- HUD 글자 12.5px 미만, 터치 44px 미만, HUD 겹침 — `mobile-ux-checklist.md`의 `clamp(11px,…)`보다 이 팩 floor(12.5px)가 더 엄격합니다.
- 게임 밖 웹앱·대시보드에 이 어두운 팔레트를 쓰지 않습니다(→ `warm-paper-editorial`).

## 검증

```bash
python3 scripts/verify_pack.py packs/game-botw
```

실측: 스키마 통과 · 토큰 57/57 일치 · 대비 25쌍 통과(최소 일반 **6.9:1** pass on pass-bg · 최소 큰 글자 **11.39:1** · 최소 UI **6.9:1**) · floor 본문 15px·캡션 12.5px·라벨 12.5px · `preview.png` 840×1680 SHA-256 일치 · Pretendard 5굵기 `@font-face` 확인.

## 출처

- `Daegu-Agent-Crew/game-studio-infra` — `skills/style-packs/zelda-botw/`(`assets/tokens.json`·`assets/shader-tokens.glsl`·`prompts/prompts.json`·`verification-summary.json`), `qa-thresholds.json`, `docs/style-pipeline-contract.md`, `docs/mobile-ux-checklist.md`, `docs/3-stage-dev-workflow.md`
- 2026-12-28 실측: `apps/lanebound-3d/src/` hex 색 리터럴 138개·style token 참조 0회
