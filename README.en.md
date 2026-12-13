# FastAPI Auth + Relationships — Todo App

## Domain Model (3 entities + 2x 1:N + bidirectional)

```
User ──(1:N)── Project ──(1:N)── Todo
```

- `User.projects ↔ Project.owner` (bidirectional, `back_populates`)
- `Project.todos ↔ Todo.project` (bidirectional)
- Cascade to children on parent deletion: `User → Project`, `Project → Todo` (both `delete-orphan`).
  - Reason: children (projects/todos) have no meaning without a parent. Prevents orphaned data.

## Authentication (Approach A: session-based)

- Uses `starlette.middleware.sessions.SessionMiddleware`.
- Password: SHA-256 + static salt (for learning purposes; bcrypt/argon2 recommended for production).
- **Public**: `/`, `/login`
- **Protected**: `/app/**` (Depends `get_current_user` → redirects to `/login` if None)

### Public/Protected Route Table

| Route | Public/Protected | Notes |
|---|---|---|
| `/` | Public | Home |
| `/login` | Public | Login form |
| `POST /login` | Public | Login processing |
| `POST /logout` | Public (clears session) | Logout |
| `/app/projects` | Protected | Project list/add |
| `/app/projects/{id}` | Protected | Project detail + todos |
| `POST /app/projects/{id}/todos` | Protected | Add todo |
| `POST /app/todos/{id}/toggle` | Protected | Change status (todo↔done) |

## Status Change Logic

`Todo.status`: toggles `"todo"` ↔ `"done"` (`POST /app/todos/{id}/toggle`).
- A "business feature with changing state" that goes beyond simple CRUD.
- The result is reflected immediately on screen (strikethrough + status text).

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
# http://localhost:8000
# Test account: alice / pw (auto-seeded at startup)
```

## Why This Authentication Approach Was Chosen (Session vs JWT)

Session-based was chosen. Reasons:
1. It's a server-side rendered (SSR) UI, so cookies are a natural fit.
2. Simple browser-server flow. No need for the complexity of token storage, expiration, and reissuance.
3. At this learning stage, there's no need to bring in the benefits of stateless tokens (multiple servers, mobile) just for their own sake.
