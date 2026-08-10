import os
import streamlit as st
import requests
import folium
from streamlit_folium import st_folium

# ======================
# CONFIG
# ======================
KAKAO_REST_API_KEY = os.getenv("KAKAO_REST_API_KEY", "")  # 환경변수로 관리 (하드코딩 금지)
BACKEND_ROUTE_API = "http://backend:8000/api/route/calculate"

SERVICE_BOUNDARY = {
    "min_lat": 37.605,
    "max_lat": 37.630,
    "min_lon": 126.910,
    "max_lon": 126.940,
}

# ======================
# Utils
# ======================
@st.cache_data(show_spinner=False)
def geocode_address_kakao(query: str):
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}
    params = {"query": query, "size": 1}

    try:
        res = requests.get(url, headers=headers, params=params, timeout=5)
        if res.status_code != 200:
            return None

        data = res.json().get("documents", [])
        if not data:
            return None

        return float(data[0]["y"]), float(data[0]["x"])
    except:
        return None


def is_inside_service_area(lat, lon):
    return (
        SERVICE_BOUNDARY["min_lat"] <= lat <= SERVICE_BOUNDARY["max_lat"]
        and SERVICE_BOUNDARY["min_lon"] <= lon <= SERVICE_BOUNDARY["max_lon"]
    )


def get_safe_route(start_lat, start_lon, end_lat, end_lon):
    payload = {
        "start_lat": start_lat,
        "start_lon": start_lon,
        "end_lat": end_lat,
        "end_lon": end_lon,
    }
    try:
        res = requests.post(BACKEND_ROUTE_API, json=payload, timeout=30)
        if res.status_code == 200:
            return res.json()
    except:
        pass
    return None


def get_color(score):
    if score >= 0.8:
        return "#008000"
    elif score >= 0.5:
        return "#FFA500"
    else:
        return "#FF0000"


# ======================
# Streamlit Init
# ======================
st.set_page_config(page_title="SafeWalk", layout="wide")

if "edges" not in st.session_state:
    st.session_state.edges = None
if "cctv_points" not in st.session_state:  # cctv 표시
    st.session_state.cctv_points = []
if "store_points" not in st.session_state: # 편의점 표시
    st.session_state.store_points = []
if "total_distance" not in st.session_state:  #경로가 얼마나 걸릴지 표시
    st.session_state.total_distance = 0
if "estimated_time" not in st.session_state:
    st.session_state.estimated_time = 0

# ======================
# Sidebar
# ======================
with st.sidebar:
    st.header("📍 경로 검색")

    show_cctv = st.checkbox("📹 CCTV 위치 표시", value=True)
    show_stores = st.sidebar.checkbox("🏪 편의점 위치 표시", value=True)

    start_text = st.text_input("출발지", "연신내역")
    end_text = st.text_input("목적지", "불광역")

    if st.button("안전 경로 찾기 ✨"):
        start_coords = geocode_address_kakao(start_text)
        end_coords = geocode_address_kakao(end_text)

        if not start_coords or not end_coords:
            st.error("❌ 위치를 찾지 못했습니다.")
            st.session_state.edges = None
            st.session_state.cctv_points = []

        elif not (
            is_inside_service_area(*start_coords)
            and is_inside_service_area(*end_coords)
        ):
            st.error("❌ 서비스 가능 지역(5개 동) 밖입니다.")
            st.session_state.edges = None
            st.session_state.cctv_points = []

        else:
            route = get_safe_route(
                start_coords[0], start_coords[1],
                end_coords[0], end_coords[1]
            )

            if not route:
                st.error("❌ 경로를 찾지 못했습니다.")
                st.session_state.edges = None
                st.session_state.cctv_points = []
            else:
                st.session_state.edges = route["edges"]
                st.session_state.cctv_points = route.get("cctv_points", [])
                st.session_state.store_points = route.get("store_points", [])
                st.session_state.total_distance = route.get("total_distance", 0)
                st.session_state.estimated_time = route.get("estimated_time", 0)
                st.success("✅ 안전 경로 계산 완료")

    if st.button("지도 초기화 🔄"):
        st.session_state.edges = None
        st.session_state.cctv_points = []
        st.session_state.store_points = []
        st.session_state.total_distance = 0
        st.session_state.estimated_time = 0


# ======================
# Main Layout
# ======================
col1, col2 = st.columns([3, 1])

with col1:
    st.subheader("🗺️ 실시간 안전 경로 탐색")

    m = folium.Map(location=[37.615, 126.925], zoom_start=15)

    if st.session_state.edges:
        edges = st.session_state.edges

        # 출발 / 도착
        folium.Marker(edges[0]["from"], popup="출발", icon=folium.Icon(color="blue")).add_to(m)
        folium.Marker(edges[-1]["to"], popup="도착", icon=folium.Icon(color="red")).add_to(m)

        # 경로 표시
        for e in edges:
            folium.PolyLine(
                locations=[e["from"], e["to"]],
                color=get_color(e["safety_score"]),
                weight=7,
                tooltip=(
                    f"안전도 {int(e['safety_score']*100)}점 | "
                    f"CCTV {e['cctv_count']}개 | "
                    f"가로등 {e['light_count']}개"
                )

            ).add_to(m)

        # 🔴 CCTV 점 표시
        if show_cctv:
            for cctv in st.session_state.cctv_points:
                folium.CircleMarker(
                    location=[cctv["lat"], cctv["lon"]],
                    radius=4,
                    color="green",
                    fill=True,
                    fill_color="red",
                    fill_opacity=0.9,
                    tooltip="CCTV"
                ).add_to(m)

        # 🟡 편의점 점 표시 (CCTV와 구분되는 스타일)
        if show_stores and "store_points" in st.session_state:
            for store in st.session_state.store_points:
                folium.CircleMarker(
                    location=[store["lat"], store["lon"]],
                    radius=5,            # CCTV보다 약간 더 크게
                    color="orange",      # 테두리는 주황색
                    fill=True,
                    fill_color="yellow", # 안쪽은 노란색
                    fill_opacity=0.9,
                    tooltip=f"편의점: {store.get('name', '')}" # 마우스 올리면 이름 표시
                ).add_to(m)

    st_folium(m, height=600, width="100%")


with col2:
    st.subheader("📊 안전 분석 리포트")

    if st.session_state.edges:
        nav_col1, nav_col2 = st.columns(2)
        with nav_col1:
            st.metric("🚶 예상 소요 시간", f"{st.session_state.estimated_time}분")
        with nav_col2:
            st.metric("📏 총 거리", f"{st.session_state.total_distance}m")
        
        st.divider()

        edges = st.session_state.edges
        avg_score = sum(e["safety_score"] for e in edges) / len(edges)
        total_cctvs = sum(e["cctv_count"] for e in edges)
        total_lights = sum(e["light_count"] for e in edges)


        st.metric("전체 경로 안전도", f"{int(avg_score * 100)}점")
        st.metric("경로 주변 CCTV 개수", f"{total_cctvs}개")
        st.metric("경로 주변 가로등 개수", f"{total_lights}개")

        st.subheader("📹 구간별 CCTV · 가로등 현황")
        st.dataframe(
            [
                {
                    "구간": i + 1,
                    "CCTV 개수": e["cctv_count"],
                    "가로등 개수": e["light_count"],
                    "안전도": int(e["safety_score"] * 100),
                }
                for i, e in enumerate(edges)
            ],
            use_container_width=True,
        )

    else:
        st.info("경로를 검색하면 분석 결과가 표시됩니다.")
