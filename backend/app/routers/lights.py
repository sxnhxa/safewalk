from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import SessionLocal

router = APIRouter(prefix="/lights", tags=["Lights"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
    
@router.get("/nearby")
def get_nearby_lights(
    lat: float,
    lon: float,
    radius: int = 200,
    db: Session = Depends(get_db)
):
    """
    특정 좌표 기준 반경 radius(m) 안의 보안등(가로등) 조회
    좌표 이상 데이터는 API 레벨에서 제외
    """

    query = text("""
        SELECT latitude, longitude, address, source_type
        FROM security_lights
        WHERE latitude BETWEEN -90 AND 90
          AND longitude BETWEEN -180 AND 180
          AND ST_Distance_Sphere(
              POINT(longitude, latitude),
              POINT(:lon, :lat)
          ) <= :radius
    """)

    result = db.execute(
        query,
        {"lat": lat, "lon": lon, "radius": radius}
    )

    lights = []
    for row in result.mappings():
        lights.append({
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
            "address": row["address"],
            "source_type": row["source_type"]
        })

    return {
        "lat": lat,
        "lon": lon,
        "radius": radius,
        "light_count": len(lights),
        "data": lights
    }
