# 🚶 SafeWalk — 서울시 안심 귀가 솔루션

서울시 실시간 도시 데이터를 활용해 **심야 시간대 보행자에게 안전한 경로를 시각화·추천**하는 웹 서비스입니다.
어두운 골목 대신 유동인구·조명 등 안전 요소를 반영한 우회 경로를 지도 위에 직관적으로 보여주는 것을 목표로 합니다.

## 🏗️ 아키텍처
```
[ Streamlit Frontend ]  ⇄  [ FastAPI Backend ]  ⇄  [ MySQL ]
        (지도/UI)              (API/데이터 처리)        (데이터 저장)
                    └── Docker Compose 로 통합 실행 ──┘
```

## 🛠️ Tech Stack
**Frontend** `Streamlit` · `Folium` · `streamlit-folium`
**Backend** `FastAPI` · `Uvicorn` · `MySQL`
**Infra** `Docker` · `Docker Compose`

## 📁 구조
```
safewalk/
├── frontend/          # Streamlit 대시보드 (지도 · UI)
│   ├── app.py
│   └── requirements.txt
├── backend/           # FastAPI 서버 (API · 데이터)
│   └── app/main.py
└── docker-compose.yml # 전체 서비스 통합 실행
```

## ▶️ 실행 방법
```bash
# Docker 로 한 번에 실행
docker-compose up --build

# 또는 개별 실행
cd backend && uvicorn app.main:app --reload   # 백엔드
cd frontend && streamlit run app.py           # 프론트엔드
```

## 📌 진행 상황
프론트엔드–백엔드 연결 및 Docker 환경 구성 완료. 지도 기반 경로 시각화 기능 개발 중입니다.

## 👥 역할
프론트엔드 대시보드 설계 및 지도(API) 데이터 연동 담당

> 겨울방학 개인/팀 프로젝트
