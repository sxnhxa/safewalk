# backend/clean_csv.py

import pandas as pd
import os

INPUT_FILE = "stores.csv"
OUTPUT_FILE = "stores_light.csv"

def clean_data():
    print("🕵️‍♂️ 마스터키로 파일 따는 중...")

    if not os.path.exists(INPUT_FILE):
        print(f"❌ '{INPUT_FILE}' 파일이 없다. backend 폴더 확인해라.")
        return

    df = None
    # 시도할 인코딩 리스트 (순서대로 찔러봄)
    encodings = ['utf-8', 'cp949', 'euc-kr', 'utf-8-sig']
    
    for enc in encodings:
        try:
            print(f"🔑 '{enc}' 키로 시도 중...", end=" ")
            df = pd.read_csv(INPUT_FILE, encoding=enc, low_memory=False)
            print("🔓 열렸다! 성공!")
            break  # 성공했으니 반복 중단
        except Exception:
            print("❌ 실패.")
            continue
            
    if df is None:
        print("\n🚨 모든 키가 안 먹힌다. 파일이 손상됐거나 CSV가 아닌 듯?")
        print("혹시 .xlsx 파일을 이름만 .csv로 바꾼 거 아님? 확인 필요.")
        return

    print(f"\n📊 원본 데이터: {len(df)}개 읽음")
    
    # 여기서부터는 똑같음 (청소 작업)
    print("🔍 편의점(GS25, CU, 세븐일레븐, 이마트24, 미니스톱) 찾는 중...")
    target_brands = ["GS25", "CU", "세븐일레븐", "이마트24", "미니스톱"]
    
    # 상호명 컬럼 찾기 (한글이라 이름이 깨졌을 수도 있어서 확인)
    # 보통 '상호명' 아니면 '업소명'임
    col_name = '상호명'
    if '상호명' not in df.columns:
        # 혹시 '업소명'으로 되어있나 확인
        for c in df.columns:
            if '상호' in str(c) or '업소' in str(c):
                col_name = c
                break
    
    if col_name not in df.columns:
        print(f"🚨 '상호명' 컬럼을 못 찾겠음. 현재 컬럼들: {df.columns[:5]}")
        return

    # 필터링
    mask = df[col_name].astype(str).apply(lambda x: any(brand in x for brand in target_brands))
    clean_df = df[mask].copy()
    
    # 필요한 컬럼만 추출 및 이름 변경
    # 위도, 경도 컬럼 이름도 확인
    lat_col = '위도'
    lon_col = '경도'
    addr_col = '도로명주소'
    
    # 컬럼 존재 여부 체크
    if lat_col not in clean_df.columns or lon_col not in clean_df.columns:
        print(f"🚨 위도/경도 컬럼이 없다. 파일 다시 확인해라.")
        print(f"컬럼 목록: {clean_df.columns}")
        return

    clean_df = clean_df[[col_name, addr_col, lat_col, lon_col]].copy()
    clean_df.rename(columns={
        col_name: "name",
        addr_col: "address",
        lat_col: "latitude",
        lon_col: "longitude"
    }, inplace=True)

    # 브랜드 컬럼 추가
    def extract_brand(name):
        for b in target_brands:
            if b in name: return b
        return "Other"
    
    clean_df['brand'] = clean_df['name'].apply(extract_brand)

    # 좌표 없는 데이터 삭제
    clean_df.dropna(subset=['latitude', 'longitude'], inplace=True)

    print(f"✨ 청소 완료! 서울시내 편의점 {len(clean_df)}개 확보.")
    
    # 저장
    clean_df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print(f"💾 '{OUTPUT_FILE}' 저장 완료! 이제 적재해라.")

if __name__ == "__main__":
    clean_data()