import streamlit as st
import requests

# 1. 페이지 설정
st.set_page_config(page_title="SafeWalk", layout="wide")

st.title("🚶 SafeWalk: 서울시 안심 귀가 솔루션")
st.markdown("---")

# 2. 은호가 만든 백엔드 서버랑 연결 테스트
st.subheader("📡 서버 연결 상태 확인")

if st.button("서버 생존 확인 (Click)"):
    try:
        # 도커 내부 통신: http://backend:8000 (서비스명 사용)
        response = requests.get("http://backend:8000/")
        if response.status_code == 200:
            st.success(f"연결 성공했농 서버 응답: {response.json()['message']}")
        else:
            st.error("서버는 켜졌는데 응답이 이상하농.")
    except Exception as e:
        st.error(f"연결 실패... 서버 꺼져있농 (에러: {e})")

st.markdown("---")
st.info("지도랑 경로는 여기에 추가될 예정임 (승하 화이팅)")

