# column-sharp — 칼럼 샤프 (v1.0.0 · candidate)

칼럼·리서치 글쓰기용 **매체 팩**입니다. `Daegu-Agent-Crew/columnist-curator-agent`의 전속 칼럼니스트 헌법(첫 두 문장 핵심 주장 · 실명·시기·수치의 현장 실패담 · 가장 강력한 반론 하나 · 질문·교훈 없이 사실과 반론 근거로 끝내기)과 `columnist_builder` 프리셋을 토큰·규칙으로 옮겼습니다. 2026-12-17~24 발행 글 4편에서 금지 구문 `"가 아니라"`가 10회(넓은 대비 구문 포함 16회) 나온 실제 실패를 안티패턴으로 담았습니다. `status: candidate` — 사용자가 채택하면 `adopted`로 올립니다.

| 파일 | 무엇 |
|---|---|
| [`pack.json`](./pack.json) | 팩 본체 — 토큰·바닥선·매체 규칙·안티패턴·체크섬·글꼴 출처 |
| [`tokens.css`](./tokens.css) | CSS Custom Properties(`--ref-*`) + Pretendard `@font-face` + 유틸리티 |
| [`preview.png`](./preview.png) | 대표 미리보기 840×1680 (첫 주장·현장 실패담·반론·좋음/나쁨 대조 예시 렌더) |
| [`SHA256SUMS`](./SHA256SUMS) | `preview.png`·`tokens.css` sha256sum 목록 |
| [`anti/contrast-phrase-violations.md`](./anti/contrast-phrase-violations.md) | 금지 구문 '가 아니라' 실패 문장 16개 원문 |

- `pack.json` sha256: `c8d7c01909c46a39e7656df885f18bdc6ebabc69dc9ba9eda34125e01240e675`
- `tokens.css` sha256: `fb5d66cbc776280b62d08e2b50eb2c2f527a327c57d89bf3bd1d300a98187fd1`
- `preview.png` sha256: `605fa5b78233a7e5aea2af5ffddeeb29898e5d9a94bacc56651daac54a73a50c`
- `SHA256SUMS` sha256: `f71bcda32f2ba9a97aab90a4456cc0537c5919a77d5f58189f366e3853fd16d5`

> 위 값은 `python3 scripts/verify_pack.py packs/column-sharp`가 실제 파일과 대조합니다. `pack.json`을 고치면 `sha256`(자기 해시)과 `checksums`(파일 해시), `SHA256SUMS`를 함께 다시 계산해야 합니다.

## 적용법

### 1) CSS

- **복사 적용 (권장)**: `tokens.css`의 `:root` · `@font-face` · 유틸리티를 프로젝트 스타일시트 맨 위에 붙입니다.
- 또는 버전을 고정한 jsDelivr CDN에서 `@import` 합니다:
  `https://cdn.jsdelivr.net/gh/Daegu-Agent-Crew/reference-pack@<커밋>/packs/column-sharp/tokens.css`
- 적용한 프로젝트 루트에는 `reference-pack.lock.json`을 두고 팩 버전·`pack.json` sha256·`tokens.css` sha256·`preview.png` sha256을 남기는 것을 권합니다.

### 2) 글꼴 (바이너리는 저장소에 없다)

- **Pretendard 400/500/600/700/800** — 본문·라벨. `tokens.css`의 `@font-face`가 jsDelivr 공식 GitHub CDN(`orioncactus/pretendard@v1.3.9`)에서 정적 woff2를 로드합니다.
- **Hahmlet** (variable 400–900) — 제목(`display`·`headline`·`title`). HTML `<head>`에 Google Fonts 링크 한 줄을 넣습니다:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@400..900&display=swap" rel="stylesheet">
```

- 합성 볼드를 막기 위해 전역에 `* { font-synthesis: none; }`를 둡니다.

### 3) 핵심 토큰

| 변수 | 값 | 쓰임 |
|---|---|---|
| `--ref-ground` | `#F7F5EF` | 종이 바탕 |
| `--ref-card` | `#FFFFFF` | 글 카드·첫 주장 패널 |
| `--ref-fill` | `#ECE9E1` | 실패담·보조 패널 |
| `--ref-text` | `#141414` | 잉크 본문·제목 |
| `--ref-quiet` | `#57534E` | 출처·캡션·주석 |
| `--ref-key` / `--ref-on-key` | `#B3261E` / `#FFFFFF` | 테라코타 포인트(첫 주장 막대·강조 한 곳) |
| `--ref-status-pass` / `-bg` | `#1F5C3A` / `#E3EFE6` | 통과 예·현장 실패담 라벨 |
| `--ref-status-info` / `-bg` | `#1D4F73` / `#E2ECF4` | 반론 라벨 |
| `--ref-status-warn` / `-bg` | `#8A3B12` / `#F7E4D6` | 금지 구문·나쁨 예 |
| `--ref-radius-md` / `sm` / `lg` / `full` | `4px` / `2px` / `8px` / `999px` | 각진 지면·알약 태그 |
| `--ref-font-body` | `'Pretendard', …` | 본문 16px·줄간격 1.8 |
| `--ref-font-display` | `'Hahmlet', 'Pretendard', Georgia, serif` | 제목 28px(serif) |

### 4) 칼럼 구조 (좋은 구조 ↔ 나쁜 구조)

**좋은 구조**

1. 제목(명사형·단정문, 20자 안팎)
2. 부제(deck)
3. **첫 문단**: 첫 두 문장 안에 가장 날카로운 주장 하나 (`cr_1_core_message 90_100` — 5초 안에 결론 파악)
4. **현장 실패담**: 실명·시기·수치가 있는 사례 최소 1건 (`require_field_case: true`, `min_verified_facts: 2`)
5. **명확한 입장 → 가장 강력한 반론 하나 + 그 반론의 근거**
6. **마무리**: 질문·교훈·요약·여운 없이 사실과 반론 근거
7. 출처 링크와 원문 발췌(글 끝)

**나쁜 구조**

- 첫 문단을 정의·배경 설명으로 시작 → 주제는 보이나 핵심이 중간에 묻힘(`cr_1` 70_88 앵커)
- `"~가 아니라"` 대비 구문으로 주장 대신 대조부터 세움 → `banned_phrases` 위반
- 스티브 잡스·코닥·타이타닉 같은 클리셰로 실패담을 대신
- 질문·"~하는 것이 시작이다" 같은 교훈 문장으로 닫기
- 불릿 목록으로 요약

**문장 대조 (실제 위반 → 고침)**

| | 예 |
|---|---|
| 나쁨 (실제 위반) | `가장 큰 병목은 기술적 한계가 아니라 모르는 것을 모른다고 인정하지 못하는 태도다.` |
| 좋음 | `가장 큰 병목은 모른다고 인정하지 못하는 태도다.` |

**금지 구문 (`banned_phrases` + linter)**: `가 아니라` · `때문이 아니다` · `혁신적인` · `게임체인저` · `패러다임 전환` (linter `HYPE_ADJECTIVES`에는 `압도적`·`전례 없는`·`미증유`·`대격변` 등도 있습니다). 통과 기준은 루브릭 2.0.0-calibrated **89.0** (essay 프리셋)입니다.

### 5) 하지 말 것

- `"~가 아니라"`·`"때문이 아니다"` 대비 구문 — `anti/contrast-phrase-violations.md`의 실제 문장 16개 참고.
- 과장 형용사·유명 클리셰·질문/교훈 마무리·불릿 요약.
- 본문 16px 아래, 줄간격 1.8 아래로 낮추기. 본문 16px는 `warm-paper-editorial`(15px)보다 한 단계 엄격합니다.

## 검증

```bash
python3 scripts/verify_pack.py packs/column-sharp
```

실측: 스키마 통과 · 토큰 57/57 일치 · 대비 25쌍 통과(최소 일반 **5.39:1** key on fill · 최소 큰 글자 **15.18:1** · 최소 UI **5.39:1**) · floor 본문 16px·캡션 13px·라벨 12.5px · `preview.png` 840×1680 SHA-256 일치 · Pretendard 5굵기 + Hahmlet 안내 확인.

## 쓰임새

- `columnist-curator-agent`의 칼럼 초안·발행 글과 온라인 읽기 페이지, 리서치 보고서 본문.
- 카드뉴스(`card` — `weekly-card`), 그림책·만화(`comic`), 게임(`game` — `game-botw`)에는 쓰지 않습니다.
