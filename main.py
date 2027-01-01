"""앱 엔트리. uvicorn main:app --reload"""

from fastapi import Depends, FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from auth.security import get_current_user, hash_password
from database import get_db, init_db
from models.entities import User
from routers.app_router import router as app_router
from routers.auth_router import router as auth_router

app = FastAPI(title="Todo Auth App")
app.add_middleware(
    SessionMiddleware,
    secret_key="codyssey-session-secret-please-change-in-prod",
)
app.include_router(auth_router)
app.include_router(app_router)

templates = Jinja2Templates(directory="templates")


@app.on_event("startup")
def on_startup():
    init_db()
    # 학습용 시드 계정: alice / pw
    from database import SessionLocal

    db = SessionLocal()
    try:
        if not db.query(User).filter(User.username == "alice").first():
            db.add(User(username="alice", password_hash=hash_password("pw")))
            db.commit()
    finally:
        db.close()


@app.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    return templates.TemplateResponse(request, "home.html", {"user": user})
