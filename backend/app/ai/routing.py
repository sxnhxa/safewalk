import osmnx as ox
import math
import networkx as nx
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import SessionLocal
from math import radians, cos, sin, asin, sqrt

# =========================
# Utils
# =========================
def clamp(value, min_v=0.0, max_v=1.0):
    return max(min_v, min(max_v, value))


def edge_midpoint(G, u, v):
    lat = (G.nodes[u]["y"] + G.nodes[v]["y"]) / 2
    lon = (G.nodes[u]["x"] + G.nodes[v]["x"]) / 2
    return lat, lon


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000  # meters
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * R * asin(sqrt(a))


# =========================
# Time / Weight
# =========================
def get_season(month):
    if month in [3, 4, 5]:
        return "spring"
    elif month in [6, 7, 8]:
        return "summer"
    elif month in [9, 10, 11]:
        return "autumn"
    else:
        return "winter"


SEASON_SUN = {
    "spring": {"sunrise": 6, "sunset": 18.5},
    "summer": {"sunrise": 5.5, "sunset": 19.5},
    "autumn": {"sunrise": 6.5, "sunset": 18},
    "winter": {"sunrise": 7.5, "sunset": 17.5},
}


def get_time_period():
    now = datetime.now()
    season = get_season(now.month)
    hour = now.hour + now.minute / 60
    sun = SEASON_SUN[season]
    return "day" if sun["sunrise"] <= hour < sun["sunset"] else "night"


WEIGHTS = {
    "day": {"cctv": 0.35, "crime": 0.25, "light": 0.1, "flow": 0.2},
    "night": {"cctv": 0.45, "crime": 0.15, "light": 0.25, "flow": 0.05},
}

BASE_SCORE = {
    "day": 0.2,
    "night": 0.1,
}


# =========================
# Placeholder scores
# =========================
def get_light_score(lat, lon):
    return 0.6


def get_crime_score(lat, lon):
    return 0.4


def get_flow_score(lat, lon):
    return 0.5


def calculate_edge_safety_score(lat, lon, time_period):
    w = WEIGHTS[time_period]
    score = BASE_SCORE[time_period]
    score += w["light"] * get_light_score(lat, lon)
    score += w["crime"] * get_crime_score(lat, lon)
    score += w["flow"] * get_flow_score(lat, lon)
    return clamp(score)


# =========================
# CCTV DB 집계 (EDGE 기준)
# =========================
def fetch_cctvs_for_edges(edge_midpoints, radius=200):
    """
    return:
      - cctv_infos: [{count, score}, ...]  (edge별)
      - all_cctv_points: set((lat, lon))   (경로 전체)
    """
    if not edge_midpoints:
        return [], set()

    lats = [lat for lat, _ in edge_midpoints]
    lons = [lon for _, lon in edge_midpoints]

    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)

    db = SessionLocal()

    try:
        result = db.execute(
            text("""
                SELECT latitude, longitude
                FROM cctvs
                WHERE latitude BETWEEN :min_lat AND :max_lat
                  AND longitude BETWEEN :min_lon AND :max_lon
            """),
            {
                "min_lat": min_lat,
                "max_lat": max_lat,
                "min_lon": min_lon,
                "max_lon": max_lon
            }
        )
        cctvs = [(row[0], row[1]) for row in result.fetchall()]
    finally:
        db.close()

    cctv_infos = []
    all_cctv_points = set()

    for edge_lat, edge_lon in edge_midpoints:
        count = 0
        for cctv_lat, cctv_lon in cctvs:
            if haversine(edge_lat, edge_lon, cctv_lat, cctv_lon) <= radius:
                count += 1
                all_cctv_points.add((cctv_lat, cctv_lon))

        score = min(count / 5, 1.0)
        cctv_infos.append({
            "count": count,
            "score": score
        })

    return cctv_infos, all_cctv_points

# =========================
# 편의점 DB 집계 (EDGE 기준)
# =========================
def fetch_stores_for_edges(edge_midpoints, radius=150):
    """
    return:
      - all_store_points: [{"name", "lat", "lon"}, ...] (경로 전체 주변 편의점)
    """
    if not edge_midpoints:
        return []

    lats = [lat for lat, _ in edge_midpoints]
    lons = [lon for _, lon in edge_midpoints]

    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)

    db = SessionLocal()

    try:
        # DB에서 이름, 위도, 경도를 가져옵니다. 테이블명은 'stores'라고 가정합니다.
        result = db.execute(
            text("""
                SELECT name, latitude, longitude
                FROM stores
                WHERE latitude BETWEEN :min_lat AND :max_lat
                  AND longitude BETWEEN :min_lon AND :max_lon
            """),
            {"min_lat": min_lat, "max_lat": max_lat, "min_lon": min_lon, "max_lon": max_lon}
        )
        stores_from_db = result.fetchall()
    finally:
        db.close()

    all_store_points = []
    seen_stores = set() # 중복 마커 방지

    for edge_lat, edge_lon in edge_midpoints:
        for name, s_lat, s_lon in stores_from_db:
            store_id = (s_lat, s_lon)
            if store_id not in seen_stores:
                if haversine(edge_lat, edge_lon, s_lat, s_lon) <= radius:
                    all_store_points.append({
                        "name": name,
                        "lat": s_lat,
                        "lon": s_lon
                    })
                    seen_stores.add(store_id)

    return all_store_points


# =========================
# 가로등 DB 집계 (EDGE 기준)
# =========================
def fetch_lights_for_edges(edge_midpoints, radius=120):
    """
    edge_midpoints: [(lat, lon), ...]
    return: edge별 가로등 개수 리스트
    """
    if not edge_midpoints:
        return []

    lats = [lat for lat, _ in edge_midpoints]
    lons = [lon for _, lon in edge_midpoints]

    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)

    db = SessionLocal()

    try:
        result = db.execute(
            text("""
                SELECT latitude, longitude
                FROM security_lights
                WHERE latitude BETWEEN :min_lat AND :max_lat
                  AND longitude BETWEEN :min_lon AND :max_lon
            """),
            {
                "min_lat": min_lat,
                "max_lat": max_lat,
                "min_lon": min_lon,
                "max_lon": max_lon
            }
        )
        lights = [(row[0], row[1]) for row in result.fetchall()]
    finally:
        db.close()

    counts = []

    for edge_lat, edge_lon in edge_midpoints:
        count = 0
        for light_lat, light_lon in lights:
            if haversine(edge_lat, edge_lon, light_lat, light_lon) <= radius:
                count += 1
        counts.append(count)

    return counts

# =========================
# Core Routing (EDGE BASED)
# =========================
def find_route_coords(G, start_lat, start_lon, end_lat, end_lon):
    if G is None:
        return None

    # 1. 가장 가까운 노드 찾기
    start_node = ox.nearest_nodes(G, X=start_lon, Y=start_lat)
    end_node = ox.nearest_nodes(G, X=end_lon, Y=end_lat)

    try:
        # 2. 최단 경로 탐색 및 총 거리(meter) 계산
        path_nodes = nx.shortest_path(G, start_node, end_node, weight="length")
        total_distance = nx.shortest_path_length(G, start_node, end_node, weight="length")
    except nx.NetworkXNoPath:
        return None

    # 3. 도보 소요 시간 계산 (성인 평균 1.34m/s 기준)
    walking_speed_mps = 1.34 
    estimated_time_min = round(total_distance / (walking_speed_mps * 60))
    if estimated_time_min == 0: estimated_time_min = 1 # 최소 1분 표시

    time_period = get_time_period()
    edges = list(zip(path_nodes[:-1], path_nodes[1:]))

    # 4. 주변 시설물 데이터 가져오기
    edge_midpoints = [edge_midpoint(G, u, v) for u, v in edges]
    cctv_infos, all_cctv_points = fetch_cctvs_for_edges(edge_midpoints)
    light_counts = fetch_lights_for_edges(edge_midpoints)
    all_store_points = fetch_stores_for_edges(edge_midpoints)

    result_edges = []

    for i, (u, v) in enumerate(edges):
        mid_lat, mid_lon = edge_midpoints[i]
        cctv_info = cctv_infos[i]
        light_count = light_counts[i]

        # 5. 안전 점수 계산 (CCTV + 가로등 가중치 반영)
        safety = calculate_edge_safety_score(mid_lat, mid_lon, time_period)
        safety += WEIGHTS[time_period]["cctv"] * cctv_info["score"]

        light_score = min(light_count / 5, 1.0)
        safety += WEIGHTS[time_period]["light"] * light_score

        safety = clamp(safety)

        result_edges.append({
            "from": (G.nodes[u]["y"], G.nodes[u]["x"]),
            "to": (G.nodes[v]["y"], G.nodes[v]["x"]),
            "safety_score": safety,
            "cctv_count": cctv_info["count"],
            "light_count": light_count,
        })

    # 6. 최종 결과 반환 (거리와 시간 정보 추가)
    return {
        "edges": result_edges,
        "num_edges": len(result_edges),
        "total_distance": round(total_distance), # 총 거리 (m)
        "estimated_time": estimated_time_min,    # 소요 시간 (분)
        "time_period": time_period,
        "weights": WEIGHTS[time_period],
        "cctv_points": [
            {"lat": lat, "lon": lon}
            for lat, lon in all_cctv_points
        ],
        "store_points": all_store_points
    }