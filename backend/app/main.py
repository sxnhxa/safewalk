from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "서버 잘 돌아간다잇 아예! 게써!!! 예아ㅏ~@!~!~!!"}

@app.get("/health")
def health_check():
    return {"status": "ok", "db": "not connected yet"}