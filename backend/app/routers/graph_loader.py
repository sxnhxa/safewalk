import osmnx as ox
import os

GRAPH_PATH = "/app/data/yeonsinnae_bulgwang.graphml"

def load_yeonsinnae_bulgwang_graph():
    """
    1. 파일 로드 시도
    2. 파일이 깨졌거나 없으면 -> 삭제 후 다시 다운로드
    """
    # 1. 파일이 존재하면 로드 시도
    if os.path.exists(GRAPH_PATH):
        try:
            print(f"[Info] '{GRAPH_PATH}' 파일 발견! 로드 시도...")
            return ox.load_graphml(GRAPH_PATH)
        except Exception as e:
            print(f"⚠️ 파일이 깨져있습니다 ({e}). 기존 파일 삭제 후 다시 받습니다.")
            os.remove(GRAPH_PATH) # 깨진 파일 삭제

    # 2. 다운로드 및 저장 (파일 없거나 깨졌을 때 실행됨)
    print("[Info] 연신내-불광 데이터(반경 1200m) 다운로드 시작...")
    
    center_point = (37.615, 126.925)
    # dist=1200, network_type="walk", simplify=True
    G = ox.graph_from_point(
        center_point, 
        dist=1200, 
        network_type="walk", 
        simplify=True
    )
    
    # 3. 정상 파일로 저장
    print(f"[Info] 다운로드 완료. '{GRAPH_PATH}'에 저장 중...")
    ox.save_graphml(G, GRAPH_PATH)
    
    return G