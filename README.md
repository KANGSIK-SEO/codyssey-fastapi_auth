# FastAPI Auth + 연관관계 — Todo App

## 도메인 모델 (3개 + 1:N 2개 + 양방향)

```
User ──(1:N)── Project ──(1:N)── Todo
```

- `User.projects ↔ Project.owner` (양방향, `back_populates`)
- `Project.todos ↔ Todo.project` (양방향)
- 부모 삭제 시 자식 cascade: `User → Project`, `Project → Todo` (모두 `delete-orphan`).
  - 이유: 자식(프로젝트/할 일)이 부모 없이 존재할 의미 없음. 데이터 고립 방지.

## 인증 (방식 A: 세션 기반)

- `starlette.middleware.sessions.SessionMiddleware` 사용.
- 비밀번호: SHA-256 + 정적 솔트 (학습용; 실서비스는 bcrypt/argon2 권장).
- **공개**: `/`, `/login`
- **보호**: `/app/**` (Depends `get_current_user` → None이면 `/login` 리다이렉트)

### 공개/보호 경로 표

| 경로 | 공개/보호 | 비고 |
|---|---|---|
| `/` | 공개 | 홈 |
| `/login` | 공개 | 로그인 폼 |
| `POST /login` | 공개 | 로그인 처리 |
| `POST /logout` | 공개 (단 세션 클리어) | 로그아웃 |
| `/app/projects` | 보호 | 프로젝트 목록·추가 |
| `/app/projects/{id}` | 보호 | 프로젝트 상세 + 할 일 |
| `POST /app/projects/{id}/todos` | 보호 | 할 일 추가 |
| `POST /app/todos/{id}/toggle` | 보호 | 상태 변경 (todo↔done) |

## 상태 변경 로직

`Todo.status`: `"todo"` ↔ `"done"` 토글 (`POST /app/todos/{id}/toggle`).
- 단순 CRUD를 넘어선 "상태가 바뀌는 비즈니스 기능".
- 화면에 변경 결과 즉시 반영(취소선 + 상태 텍스트).

## 실행

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
# http://localhost:8000
# 테스트 계정: alice / pw  (스타트업 시 자동 시드)
```

## 인증 방식 선택 사유 (세션 vs JWT)

세션 채택. 이유:
1. 서버 사이드 렌더링(SSR) UI라 쿠키와 자연스러움.
2. 브라우저-서버 간단 흐름. 토큰 저장·만료·재발급 복잡도 불필요.
3. 학습 단계에서 stateless 토큰의 이점(다중 서버, 모바일)을 굳이 가져갈 필요 없음.
