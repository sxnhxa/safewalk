# backend/load_stores.py

import pandas as pd
from sqlalchemy import create_engine, Float, String, Integer
import os

# DB 접속 정보 (비밀번호: safe_password / DB명: safewalk)
DATABASE_URL = "mysql+pymysql://root:safe_password@db:3306/safewalk"
engine = create_engine(DATABASE_URL)

# 아까 청소해서 만든 깨끗한 파일
CSV_FILE = "stores_light.csv"

def load_stores():
    print("🚚 편의점 DB 적재 시작...")

    if not os.path.exists(CSV_FILE):
        print(f"❌ '{CSV_FILE}' 파일이 없다! 청소(clean_csv.py) 먼저 돌려라.")
        return

    # 1. 파일 읽기 (utf-8-sig로 저장했으니 그걸로 읽음)
    try:
        df = pd.read_csv(CSV_FILE, encoding='utf-8-sig')
    except:
        # 혹시 모르니 utf-8도 시도
        df = pd.read_csv(CSV_FILE, encoding='utf-8')
        
    print(f"📦 데이터 {len(df)}개 준비 완료.")

    # 2. DB에 넣기 (기존 거 있으면 지우고 새로 만듦: replace)
    print("💾 DB에 밀어 넣는 중... (잠깐 멈출 수 있음)")
    
    df.to_sql(
        name='stores', 
        con=engine, 
        if_exists='replace', # 덮어쓰기 모드
        index=False,
        dtype={
            "name": String(255),
            "brand": String(50),
            "latitude": Float,
            "longitude": Float,
            "address": String(255)
        }
    )
    print("🎉 대성공! 편의점 데이터 DB에 다 들어갔다!")

if __name__ == "__main__":
    load_stores()