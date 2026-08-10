-- 1. DB 생성
CREATE DATABASE IF NOT EXISTS safewalk;
USE safewalk;

-- 2. 사용자 테이블 
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,      -- 내부 관리용 번호
    device_id VARCHAR(255) NOT NULL UNIQUE, -- 기기 고유 ID (UUID) -> 이게 아이디 역할
    nickname VARCHAR(50) DEFAULT '익명',    -- 닉네임 (나중에 랜덤 생성 하든가)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. 신고 테이블 (Reports) 
CREATE TABLE IF NOT EXISTS reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,                          -- 누가 신고했는지 (users 테이블의 id 참조)
    latitude DECIMAL(10, 8) NOT NULL,     -- 위도
    longitude DECIMAL(11, 8) NOT NULL,    -- 경도
    content TEXT,                         -- 신고 내용
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- (테스트용) 가짜 유령 회원 하나 넣어두기
INSERT INTO users (device_id, nickname) VALUES ('test-uuid-12345', '테스트회원');
-- 4. CCTV 테이블 
CREATE TABLE IF NOT EXISTS cctvs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    latitude DECIMAL(10, 8) NOT NULL,     -- 위도 (37...)
    longitude DECIMAL(11, 8) NOT NULL,    -- 경도 (126...)
    address VARCHAR(255),                 -- 상세 주소 (갈현2동...)
    cctv_count INT DEFAULT 1,             -- 카메라 개수
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- (성능 최적화) 지도에서 범위 검색할 때 느려지지 말라고 인덱스 걸어둠
CREATE INDEX idx_lat_lon ON cctvs (latitude, longitude);    
