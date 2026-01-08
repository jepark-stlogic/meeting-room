# 회의실 예약 시스템

Vue 3 + FastAPI + PostgreSQL 기반의 회의실 예약 시스템입니다.

## 기술 스택

- **프론트엔드**: Vue 3, Vite, Pinia, Vue Router
- **백엔드**: FastAPI, SQLAlchemy, Pydantic
- **데이터베이스**: PostgreSQL
- **인프라**: Docker, Docker Compose

## 시작하기

### 사전 요구사항

- Docker
- Docker Compose

### 실행 방법

1. 프로젝트 클론 후 디렉토리로 이동:

```bash
cd meetingroom_reservation
```

2. Docker Compose로 전체 서비스 실행:

```bash
docker-compose up --build
```

3. 브라우저에서 접속:
   - **프론트엔드**: http://localhost:3000
   - **백엔드 API 문서**: http://localhost:8000/docs

### 개발 모드

변경사항이 자동으로 반영됩니다 (핫 리로드 지원).

## 주요 기능

### 1. 사용자 인증
- 회원가입 (이름 + 비밀번호)
- 로그인 (JWT 토큰 기반)

### 2. 회의실 관리
- 회의실 등록
- 회의실 목록 조회
- 회의실 삭제

### 3. 예약 시스템
- 날짜 선택 (달력)
- 타임슬롯 시각화 (30분 단위, 09:00~18:00)
- 드래그/클릭으로 시간 선택
- 예약 생성/취소
- 내 예약 목록 조회

## API 엔드포인트

| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | /api/auth/register | 회원가입 |
| POST | /api/auth/login | 로그인 |
| GET | /api/auth/me | 현재 사용자 정보 |
| GET | /api/rooms | 회의실 목록 |
| POST | /api/rooms | 회의실 등록 |
| DELETE | /api/rooms/{id} | 회의실 삭제 |
| GET | /api/reservations | 예약 목록 (필터 가능) |
| GET | /api/reservations/my | 내 예약 목록 |
| POST | /api/reservations | 예약 생성 |
| DELETE | /api/reservations/{id} | 예약 취소 |

## 프로젝트 구조

```
meetingroom_reservation/
├── docker-compose.yml
├── README.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── database.py
│       ├── models/
│       ├── schemas/
│       ├── routers/
│       └── services/
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── App.vue
        ├── main.js
        ├── api/
        ├── assets/
        ├── components/
        ├── router/
        ├── stores/
        └── views/
```

## 환경 변수

### 설정 방법

1. `.env.example` 파일을 `.env`로 복사:
```bash
cp .env.example .env
```

2. `.env` 파일을 열어 필요한 값 설정:
```env
# PostgreSQL 설정
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=meetingroom

# 백엔드 설정
SECRET_KEY=your-secret-key-change-in-production

# OpenAI API 키 (AI 챗봇 사용 시)
OPENAI_API_KEY=sk-your-api-key-here
```

### 환경변수 목록

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| `POSTGRES_USER` | PostgreSQL 사용자명 | postgres |
| `POSTGRES_PASSWORD` | PostgreSQL 비밀번호 | postgres |
| `POSTGRES_DB` | 데이터베이스명 | meetingroom |
| `SECRET_KEY` | JWT 시크릿 키 | your-secret-key... |
| `OPENAI_API_KEY` | OpenAI API 키 (선택) | - |

## 라이선스

MIT

