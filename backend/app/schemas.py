from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# 1. [로그인] 승하가 보낼 거 (UUID만 띡 보냄)
class UserLogin(BaseModel):
    device_id: str

# 2. [로그인] 동엽이가 돌려줄 거 (유저 정보)
class UserResponse(BaseModel):
    id: int
    device_id: str
    nickname: str
    class Config:
        from_attributes = True

# 3. [신고] 승하가 보낼 신고 내용
class ReportCreate(BaseModel):
    user_id: int
    latitude: float
    longitude: float
    content: str

# 4. [신고] 동엽이가 보여줄 신고 내역
class ReportResponse(ReportCreate):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True