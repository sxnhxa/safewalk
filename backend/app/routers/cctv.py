from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import SessionLocal

# 1. 'router'라는 이름의 배달 가방을 먼저 정의해야 합니다. (이게 빠져서 에러난 거예요!)
router = APIRouter(prefix="/cctvs", tags=["CCTV"])

# DB 세션 열고 닫는 함수
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/nearby")
def get_nearby_cctvs(
    lat: float,
    lon: float,
    radius: int = 200,   # 기본 200m
    db: Session = Depends(get_db)
):
    """
    특정 좌표(lat, lon) 기준 반경 radius(m) 안의 CCTV 리스트와 개수 반환
    """

    # 2. SQL 쿼리 실행 (이름으로 매핑해서 더 정확하게 가져오도록 수정)
    query = text("""
        SELECT id, latitude, longitude, address, cctv_count
        FROM cctvs
        WHERE ST_Distance_Sphere(
            POINT(longitude, latitude),
            POINT(:lon, :lat)
        ) <= :radius
    """)

    result = db.execute(
        query,
        {"lat": lat, "lon": lon, "radius": radius}
    )
    
    # 3. 결과 데이터를 리스트로 변환 (mappings를 쓰면 더 안전합니다)
    cctv_list = []
    for row in result.mappings():
        cctv_list.append({
            "latitude": row["latitude"],
            "longitude": row["longitude"],
            "address": row["address"],
            "cctv_count": row["cctv_count"]
        })

    # 4. 최종 데이터 반환 (이제 'data'가 포함됩니다!)
    return {
        "lat": lat,
        "lon": lon,
        "radius": radius,
        "cctv_count": len(cctv_list),
        "data": cctv_list
    }
