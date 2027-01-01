"""공개 라우트 (로그인/로그아웃)."""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.status import HTTP_303_SEE_OTHER

from database import get_db
from repositories.repos import UserRepo
from services.services import AuthService

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/login")
def login_form(request: Request):
    """로그인 화면을 보여준다."""
    return templates.TemplateResponse(request, "login.html", {"error": None})


@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    """아이디와 비밀번호를 확인하고 세션에 사용자 정보를 저장한다."""
    svc = AuthService(UserRepo(db))
    user = svc.login(username, password)
    if user is None:
        return templates.TemplateResponse(
            request,
            "login.html",
            {"error": "아이디 또는 비밀번호가 잘못되었습니다."},
            status_code=400,
        )
    request.session["user_id"] = user.id
    request.session["username"] = user.username
    return RedirectResponse(
        url="/app/projects", status_code=HTTP_303_SEE_OTHER
    )


@router.post("/logout")
def logout(request: Request):
    """세션을 비우고 홈으로 보낸다."""
    request.session.clear()
    return RedirectResponse(url="/", status_code=HTTP_303_SEE_OTHER)
