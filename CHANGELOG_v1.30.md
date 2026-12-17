## v1.30 (2026-12-17)
- Tailwind CSS v4(브라우저 빌드, jsDelivr CDN) 연결. 기존 CSS는 그대로 두고 프리플라이트(전역 리셋)는 불러오지 않아 화면 모양은 v1.29와 같음.
- 프로젝트 색·글꼴·모서리 값(--night, --ink, --silver, --fog, --navy, --happy/sad/bad/true, --serif/--sans, --r/--r2)을 Tailwind 테마로 연결: `bg-night`, `text-silver`, `font-serif`, `rounded-r` 등으로 사용 가능.
- CDN을 불러오지 못해도(오프라인) 게임은 정상 동작 — 기존 CSS가 모든 화면을 담당.
