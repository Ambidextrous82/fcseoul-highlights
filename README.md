# FC Seoul Highlights

**FC서울** 공식 경기 하이라이트를 한눈에 모아보고 모바일 홈 화면 앱(PWA)으로 빠르게 실행하는 초경량 웹앱입니다.
(`Ambidextrous82/atletico-highlights` 아키텍처 기반)

## 주요 특징
- **노-임베드(No-Embed) 카드 대시보드**: 임베드 없이 썸네일 클릭 시 YouTube 앱/웹으로 즉시 이동
- **다중 공식 채널 수집**:
  - `K리그 하이라이트` (`UCYVxbD_KLbC39PPW9iTBcmQ`) — K리그1 / ACL 풀·2분·30분 하이라이트
  - `쿠팡플레이 스포츠` (`UCnBht7BrOx-A328KFXgysqQ`) — 주요 경기 2분 하이라이트
- **오탐 차단 필터 (`scripts/filter.py`)**: 서울 이랜드 FC(`서울E`, `SeoulE`, `K리그2`), 쇼츠, 훈련, 인터뷰 등 자동 제외
- **검빨 테마 & PWA**: FC서울 검정-빨강 컬러 아이덴티티, Android/iOS 홈 화면 추가, 스포일러 방지 토글

## 디렉토리 구조
```text
fcseoul-highlights/
├── .github/workflows/
│   ├── ci.yml                  # pytest CI
│   └── sync-highlights.yml     # 30분 주기 + 매일 08:00 KST 하이라이트 동기화
├── docs/                       # Cloudflare Pages / GitHub Pages 정적 루트
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   ├── sw.js
│   ├── manifest.webmanifest
│   └── data/highlights.json
├── scripts/
│   ├── fetcher.py              # YouTube RSS 수집기
│   ├── filter.py               # FC서울 하이라이트 판별 & 서울E 제외 필터
│   ├── matches.py              # K리그 일정/스코어 어댑터 (Phase 2 확장용)
│   └── sync.py                 # 증분 동기화 및 JSON 갱신
└── tests/
```

## 로컬 실행 및 테스트
```bash
pip install httpx pytest
pytest -v
python scripts/sync.py
```
