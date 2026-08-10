from fastapi import FastAPI
from contextlib import asynccontextmanager
# [Docker 경로 수정] app.xxx 제거 -> 같은 폴더 모듈 바로 import
from database import engine, Base
from routers import map, cctv, graph_loader,lights

# 1. 서버 수명주기 관리 (Lifespan)
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 SafeWalk 서버 가동! 연신내-불광 지도 로딩 시작...")
    
    # DB 테이블 생성 (안전장치 - init.sql 있으면 주석 처리 가능)
    # Base.metadata.create_all(bind=engine)

    try:
        # 지도 로딩 (파일 있으면 바로 로드, 없으면 다운로드)
        graph = graph_loader.load_yeonsinnae_bulgwang_graph()
        app.state.graph = graph  # 전역 메모리에 저장
        print("✅ 지도 로딩 완료! (연신내-불광)")
    except Exception as e:
        print(f"❌ 지도 로딩 실패: {e}")
        app.state.graph = None
    
    yield  # 서버 실행 중
    
    print("👋 서버 종료. 메모리 정리 중...")
    app.state.graph = None

# 2. 앱 생성
app = FastAPI(lifespan=lifespan)

# 3. 라우터 등록
app.include_router(map.router, prefix="/api", tags=["Map"])
app.include_router(cctv.router, prefix="/api", tags=["CCTV"])
app.include_router(lights.router, prefix="/api", tags=["Light"])
@app.get("/")
def read_root():
    return {"message": "SafeWalk Backend is Running!"}