# 1. 파이썬 3.10으로 시작
FROM python:3.10-slim

# 2. 작업 폴더 생성
WORKDIR /app

# 3. 라이브러리 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. 소스 코드 복사
COPY . .

# 5. Streamlit 실행 (포트 8501)
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]