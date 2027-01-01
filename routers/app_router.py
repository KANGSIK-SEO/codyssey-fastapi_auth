"""보호 라우트 (로그인 필수)."""

from contextlib import suppress

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.status import HTTP_303_SEE_OTHER

from auth.security import get_current_user
from database import get_db
from repositories.repos import ProjectRepo, TodoRepo
from services.services import ProjectService, TodoService

router = APIRouter(prefix="/app")
templates = Jinja2Templates(directory="templates")


def _login_redirect():
    return RedirectResponse(url="/login", status_code=HTTP_303_SEE_OTHER)


@router.get("/projects")
def list_projects(request: Request, db: Session = Depends(get_db)):
    """내 프로젝트 목록 화면을 보여준다."""
    user = get_current_user(request, db)
    if user is None:
        return _login_redirect()
    svc = ProjectService(ProjectRepo(db))
    projects = svc.list_for(user.id)
    return templates.TemplateResponse(
        request, "projects.html", {"user": user, "projects": projects}
    )


@router.post("/projects")
def create_project(
    request: Request, name: str = Form(""), db: Session = Depends(get_db)
):
    """프로젝트를 만들고 목록으로 돌아간다."""
    user = get_current_user(request, db)
    if user is None:
        return _login_redirect()
    svc = ProjectService(ProjectRepo(db))
    # 단순화: 잘못된 입력은 그냥 목록으로 (현업이라면 에러 표시)
    with suppress(ValueError):
        svc.create_for(user.id, name)
    return RedirectResponse(
        url="/app/projects", status_code=HTTP_303_SEE_OTHER
    )


@router.get("/projects/{pid}")
def project_detail(request: Request, pid: int, db: Session = Depends(get_db)):
    """내 프로젝트의 상세 화면을 보여준다.

    없거나 남의 프로젝트이면 404 화면을 보여준다.
    """
    user = get_current_user(request, db)
    if user is None:
        return _login_redirect()
    psvc = ProjectService(ProjectRepo(db))
    project = psvc.get_owned(pid, user.id)
    if project is None:
        return templates.TemplateResponse(
            request, "not_found.html", {"user": user}, status_code=404
        )
    return templates.TemplateResponse(
        request, "project_detail.html", {"user": user, "project": project}
    )


@router.post("/projects/{pid}/todos")
def add_todo(
    request: Request,
    pid: int,
    title: str = Form(""),
    db: Session = Depends(get_db),
):
    """내 프로젝트에 할 일을 추가하고 상세 화면으로 돌아간다."""
    user = get_current_user(request, db)
    if user is None:
        return _login_redirect()
    psvc = ProjectService(ProjectRepo(db))
    project = psvc.get_owned(pid, user.id)
    if project is None:
        return _login_redirect()
    tsvc = TodoService(TodoRepo(db))
    with suppress(ValueError):
        tsvc.add(pid, title)
    return RedirectResponse(
        url=f"/app/projects/{pid}", status_code=HTTP_303_SEE_OTHER
    )


@router.post("/todos/{tid}/toggle")
def toggle_todo(request: Request, tid: int, db: Session = Depends(get_db)):
    """할 일의 완료 상태를 바꾸고 프로젝트 화면으로 돌아간다."""
    user = get_current_user(request, db)
    if user is None:
        return _login_redirect()
    tsvc = TodoService(TodoRepo(db))
    todo = tsvc.toggle(tid)
    if todo is None:
        return _login_redirect()
    # 권한 체크: 해당 todo의 project가 user 소유인지
    psvc = ProjectService(ProjectRepo(db))
    project = psvc.get_owned(todo.project_id, user.id)
    if project is None:
        return _login_redirect()
    return RedirectResponse(
        url=f"/app/projects/{todo.project_id}", status_code=HTTP_303_SEE_OTHER
    )
