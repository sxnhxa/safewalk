# 1. 파이썬 3.10 버전으로 시작
FROM python:3.10-slim

# 2. 작업할 폴더 만들기
WORKDIR /app

# 3. 라이브러리 목록 복사하고 설치하기
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. 소스 코드 복사하기
COPY ./app /app

# 5. 서버 실행 명령어 (FastAPI 켜라!)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]