# database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. DB 접속 정보 (아까 loader.py랑 똑같음, 포트 3307 주의!)
# 형식: mysql+pymysql://아이디:비번@주소:포트/DB이름
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://user:user_password@safewalk-db:3306/safewalk"



# 2. 엔진 생성 (DB랑 연결하는 핵심 부품)
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 3. 세션 생성 (DB랑 대화하는 통로)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. 베이스 클래스 (앞으로 만들 모델들이 상속받을 뼈대)
Base = declarative_base()

# 5. DB 세션 가져오는 함수 (나중에 API에서 갖다 씀)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_recycle=3600,  # 1시간마다 커넥션 재생성 (DB 타임아웃 방지)
    pool_pre_ping=True  # 요청 보내기 전 연결 살아있는지 체크 (강추 ⭐)
)