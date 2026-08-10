import pandas as pd
from sqlalchemy import create_engine, Float, String
import os

# 1. DB 연결 (비번: safe_password 확인됨)
DATABASE_URL = "mysql+pymysql://root:safe_password@db:3306/safewalk"
engine = create_engine(DATABASE_URL)

CSV_FILE = "security_lights.csv"

def load_security_lights():
    print("🔄 보안등 데이터 로딩 시작...")

    if not os.path.exists(CSV_FILE):
        print(f"❌ '{CSV_FILE}' 파일이 없습니다. 파일 위치 확인하세요.")
        return

    # 2. CSV 읽기
    try:
        df = pd.read_csv(CSV_FILE, encoding='cp949')
    except:
        df = pd.read_csv(CSV_FILE, encoding='utf-8')

    print(f"📊 원본 데이터: {len(df)}개 읽음")

    # 3. [에러 해결] 컬럼 매핑 (이름 절대 안 겹치게 설정)
    # 도로명 -> road_addr, 지번 -> jibun_addr 로 임시 분리
    column_mapping = {
        "위도": "latitude", "WGS84위도": "latitude", "lat": "latitude",
        "경도": "longitude", "WGS84경도": "longitude", "lon": "longitude",
        "소재지도로명주소": "road_addr",
        "소재지지번주소": "jibun_addr"
    }
    df.rename(columns=column_mapping, inplace=True)

    # 4. [주소 병합] 도로명 우선, 없으면 지번 사용 (에러 원인 완벽 차단)
    # 컬럼이 아예 없는 경우를 대비해 생성
    if 'road_addr' not in df.columns: df['road_addr'] = None
    if 'jibun_addr' not in df.columns: df['jibun_addr'] = None
    
    # address 컬럼 새로 생성 (fillna로 병합)
    df['address'] = df['road_addr'].fillna(df['jibun_addr']).fillna("주소미상")

    # 5. 필요한 데이터만 깔끔하게 추출
    # 이제 address 컬럼이 하나로 합쳐졌으니 충돌 안 남
    save_df = df[['latitude', 'longitude', 'address']].copy()
    save_df['source_type'] = 'security_light'
    
    # 좌표 없는 데이터 삭제
    save_df = save_df.dropna(subset=['latitude', 'longitude'])

    # -----------------------------------------------------------
    # [🔥 논리적 교정] 위도가 90을 넘는 건 지구상에 없음 -> 100% 경도임
    # -----------------------------------------------------------
    # 위도(latitude) 컬럼에 90보다 큰 숫자(예: 126.xxx)가 있다면 뒤집힌 거임.
    inverted_mask = save_df['latitude'] > 90
    inverted_count = inverted_mask.sum()

    if inverted_count > 0:
        print(f"🚨 [감지] 위도/경도 바뀐 데이터 {inverted_count}개 발견! (위도가 90 넘음)")
        print("🔧 정상 위치로 강제 교정 중...")
        
        # 해당 행들만 위도 <-> 경도 맞교환 (Numpy 값 교환 방식 사용)
        save_df.loc[inverted_mask, ['latitude', 'longitude']] = \
            save_df.loc[inverted_mask, ['longitude', 'latitude']].values
            
        print("✅ 교정 완료.")
    else:
        print("✅ 뒤집힌 데이터 없음. (모든 위도가 90 이하임)")
    # -----------------------------------------------------------

    print(f"💾 최종 {len(save_df)}개 데이터 DB 적재 중... (덮어쓰기)")
    
    save_df.to_sql(
        name='security_lights', 
        con=engine, 
        if_exists='replace', 
        index=False,
        dtype={
            "latitude": Float, 
            "longitude": Float, 
            "address": String(255), 
            "source_type": String(50)
        }
    )

    print("🎉 성공! 에러 없이 완벽하게 들어갔다.")

if __name__ == "__main__":
    load_security_lights()