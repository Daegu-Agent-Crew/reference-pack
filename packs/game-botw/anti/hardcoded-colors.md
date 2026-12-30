# 실제 실패 사례 — 게임 코드에 색·수치 하드코딩 (lanebound-3d, 2026-12-28 실측)

출처: `Daegu-Agent-Crew/game-studio-infra` (2026-12-28 기준 `main`)

## 관찰 (실측)

- `apps/lanebound-3d/src/`에서 `#RRGGBB` 색 리터럴만 **138개**, 5개 파일에 흩어져 있다:
  `src/core/state.ts`, `src/core/config.ts`, `src/render/effects.ts`, `src/ui/hud.ts`, `src/main.ts`
  (예: `src/core/state.ts:327` `'#ffd166'`, `:344` `'#ffe08a'`, `:450` `'#ff5f8a'`, `:517` `'#ffb454'`).
- 같은 소스에서 `skills/style-packs/…` 또는 `tokens.json`을 읽는 참조는 **0회**다.
- `src/render/scene.ts:36`은 봇와이드 haze 색과 같은 값을 리터럴로 박았다:
  `scene.fog = new THREE.FogExp2(0xa4aa94, 0.008);`
- `game-studio-infra`에는 이미 `skills/style-packs/zelda-botw/`(팔레트 7색·조명·안개·카메라)와 `qa-thresholds.json`(팔레트 ΔE ≤10 등)이 있는데도 `lanebound-3d` 앱은 소비하지 않았다.

## 왜 안티패턴인가

스타일 팩 수치를 바꿔도 앱 색이 따라오지 않고, 화면과 기준의 드리프트를 QA(ΔE·휘도·채도)로 잴 수 없다. "팔레트가 있다"와 "제작 코드가 팔레트를 읽는다"는 다른 일이다.

## 어떻게 고치나

- 색·조명·안개 수치는 이 팩의 `prompt_slots`(`palette_hex`·`lighting_floor`·`atmosphere`·`camera`·`qa_thresholds`) 또는 `game-studio-infra` style pack 토큰에서 한 곳으로 읽는다.
- HUD 상태색은 `--ref-status-*`(pass `#9BD07A` / info `#9AD4E0` / warn `#F2B36B`)만 쓰고, 아트 팔레트는 `--game-*`(`color.extra`)에서 읽는다.
- 조명·카메라·안개는 `tokens.json` 수치를 그대로 넘기고 코드에 상수로 다시 적지 않는다.
