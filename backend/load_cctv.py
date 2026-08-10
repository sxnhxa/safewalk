import os
import pandas as pd
from sqlalchemy import create_engine

def upload():
    try:
        # DB 연결 (승하님 설정 3307)
        engine = create_engine("mysql+pymysql://root:safe_password@localhost:3307/safewalk")
        
        # [수정된 부분] find 명령어로 찾은 진짜 주소입니다.
        file_path = 'data/init.sql/clean_cctv_final.csv'
        
        print(f"📡 DB 서버에 연결 시도 중...")
        print(f"🔍 파일을 찾는 중: {file_path}")
        
        # 파일이 있는지 한 번 더 확인
        if not os.path.exists(file_path):
            print(f"❌ 에러: {file_path} 경로에 파일이 없습니다. 경로를 다시 확인해주세요.")
            return

        df = pd.read_csv(file_path)
        print(f"📖 데이터를 성공적으로 읽었습니다. (총 {len(df)}행)")
        
        # 한글 헤더 -> 영어 컬럼명 매핑
        df = df.rename(columns={
            '위도': 'latitude',
            '경도': 'longitude',
            '주소': 'address',
            'CCTV_수': 'cctv_count'
        })
        
        # DB 전송
        df.to_sql('cctvs', con=engine, if_exists='append', index=False)
        print("✅ 성공: 모든 CCTV 데이터가 DB에 저장되었습니다!")
        
    except Exception as e:
        print(f"❌ 실패: {e}")

if __name__ == "__main__":
    upload()