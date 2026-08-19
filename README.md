# 🚶 SafeWalk — 서울시 안심 귀가 솔루션

<p align="center"><img src="images/demo.png" width="760" alt="SafeWalk 실시간 안전 경로 시연" /></p>

> 실시간 CCTV·보안등 데이터와 최소 위험 비용 알고리즘을 결합해, 심야 보행자에게 **가장 안전한 귀가 경로**를 시각화·추천하는 웹 서비스입니다. (연신내–불광 지역 PoC)

## ✨ 주요 기능
- **안전 경로 탐색** — 출발지·목적지 입력 시 최단 경로가 아닌 **가장 안전한 경로**를 계산
- **실시간 안전 분석** — 경로 주변 CCTV·보안등 밀도를 반영해 **안전도 점수**를 산출
- **지도 시각화** — Folium 지도 위에 경로와 주변 CCTV 마커를 직관적으로 표시
- **가중치 조절** — 유동인구 비중·CCTV 밀도 비중을 슬라이더로 조절해 경로 재계산

## 🏗️ 아키텍처
```
[ Streamlit + Folium ]  ⇄  [ FastAPI ]  ⇄  [ MySQL ]
     프론트 (지도/UI)         백엔드 API        CCTV·보안등 데이터
        │                  ├ 안전 경로 계산 (routing.py)
        │                  ├ CCTV / 보안등 라우터
   Kakao 지오코딩 API       └ OSM 도로망 그래프 (GraphML)
                    └── Docker Compose 통합 실행 ──┘
```

## 🛠️ Tech Stack
**Frontend** `Streamlit` · `Folium` · `streamlit-folium`
**Backend** `FastAPI` · `NetworkX` · `OSMnx` · `MySQL`
**Data** 서울시 CCTV·보안등 공공데이터 · OpenStreetMap 도로망
**Infra** `Docker` · `Docker Compose`

## 📁 구조
```
safewalk/
├── frontend/            # Streamlit 대시보드 (지도·UI)
│   └── app.py
├── backend/
│   └── app/
│       ├── main.py      # FastAPI 진입점
│       ├── ai/routing.py    # 안전 경로 계산 알고리즘
│       └── routers/     # map · cctv · lights API
├── data/init.sql/       # CCTV 데이터 & 초기화 SQL
└── docker-compose.yml
```

## ▶️ 실행 방법
```bash
# 1) 카카오 지오코딩 키를 환경변수로 등록 (하드코딩 금지)
export KAKAO_REST_API_KEY="발급받은_키"

# 2) Docker 로 전체 실행
docker-compose up --build
```

## 👤 역할
프론트엔드 대시보드 설계, 지도(API) 데이터 연동, 안전 경로 시각화

> 개인/팀 프로젝트 — 연신내·불광 지역 대상 PoC

*배경지식 없이 AI를 활용하여 처음 진행해봤던 저의 첫번째 프로젝트이므로, 미완 단계입니다. 추후 배경지식을 더 넓힌 후 완성하기로 결정했습니다.*
