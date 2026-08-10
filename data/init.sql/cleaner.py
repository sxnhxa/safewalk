import pandas as pd

print("데이터 정리 시작")

# 1. (에러 방지용)
try:
    df = pd.read_csv('seoul_cctv.csv', header=None, names=range(10), engine='python', encoding='utf-8')
except:
    df = pd.read_csv('seoul_cctv.csv', header=None, names=range(10), engine='python', encoding='cp949')

# 2. 앞쪽 4개 컬럼만 가져오기
df = df.iloc[:, :4]
df.columns = ['주소', '위도', '경도', 'CCTV_수']

# 3. 헤더(제목) 줄 제거
df = df[pd.to_numeric(df['위도'], errors='coerce').notnull()]

# -------------------------------------------------------------
df['주소'] = df['주소'].astype(str).str.split('/').str[0].str.strip()
# -------------------------------------------------------------

# 4. 숫자 변환
df['CCTV_수'] = pd.to_numeric(df['CCTV_수'], errors='coerce').fillna(1)
df['위도'] = pd.to_numeric(df['위도'], errors='coerce')
df['경도'] = pd.to_numeric(df['경도'], errors='coerce')

# 5. 같은 좌표끼리 합치기
grouped = df.groupby(['위도', '경도']).agg({
    '주소': 'first', # 깨끗해진 주소 중 첫 번째 거 사용
    'CCTV_수': 'sum'
}).reset_index()

# 6. 저장
final_df = grouped[['위도', '경도', '주소', 'CCTV_수']]
final_df.to_csv('clean_cctv_final.csv', index=False, encoding='utf-8-sig')

print("완료")
print(final_df.head(5))