import pandas as pd
import pymysql

# ==========================================
# [설정] DB 접속 정보 (너네 도커 설정 확인!)
# ==========================================
DB_HOST = 'safewalk-db'  # 로컬호스트
DB_PORT = 3306         # 도커 외부 포트
DB_USER = 'root'       # 유저명
DB_PASSWORD = 'safe_password' # ★ 여기 꼭 확인해서 수정해!
DB_NAME = 'safewalk'   # 스키마 이름

def load_cctv_data():
    print("🚀 CCTV 데이터 DB 적재 시작...")

    # 1. CSV 파일 읽기
    try:
        # 파일명이 혹시 다르면 수정해 (clean_cctv_final.csv)
        df = pd.read_csv("/data/init.sql/clean_cctv_final.csv", encoding='utf-8')
        print(f"📂 CSV 파일 로드 성공: {len(df)}개 데이터")
    except FileNotFoundError:
        print("❌ 에러: 'clean_cctv_final.csv' 파일이 없습니다. 같은 폴더에 둬주세요.")
        return

    # 2. DB 연결
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            db=DB_NAME,
            port=DB_PORT,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        cursor = conn.cursor()
        print("✅ DB 연결 성공!")
    except Exception as e:
        print(f"❌ DB 연결 실패: {e}")
        print("💡 힌트: 도커 켜져 있냐? 비밀번호 맞냐?")
        return

    # 3. 데이터 넣기 (Bulk Insert)
    # 한 땀 한 땀 넣으면 밤 새니까 executemany로 한방에 쏜다.
    sql = """
    INSERT INTO cctvs (latitude, longitude, address, cctv_count) 
    VALUES (%s, %s, %s, %s)
    """

    # 데이터프레임을 리스트로 변환
    data_list = []
    for _, row in df.iterrows():
        data_list.append((row['위도'], row['경도'], row['주소'], row['CCTV_수']))

    print(f"⏳ {len(data_list)}개 데이터 DB로 전송 중... (잠시만 기다려)")

    try:
        # 기존 데이터가 있을 수 있으니 테이블 비우고 넣을까? (선택사항)
        # cursor.execute("TRUNCATE TABLE cctvs;") 
        
        cursor.executemany(sql, data_list)
        conn.commit()
        print(f"🎉 대박! 총 {len(data_list)}개 CCTV 데이터가 DB에 들어갔다.")
        print("이제 동엽이랑 승하한테 '데이터 가져가라'고 소리쳐도 됨. 👊")
    except Exception as e:
        conn.rollback()
        print(f"❌ 데이터 넣다가 에러 발생: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    load_cctv_data()