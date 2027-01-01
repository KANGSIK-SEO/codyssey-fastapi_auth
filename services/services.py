"""비즈니스 로직."""

from auth.security import hash_password, verify_password
from repositories.repos import ProjectRepo, TodoRepo, UserRepo


class AuthService:
    def __init__(self, repo: UserRepo):
        self.repo = repo

    def login(self, username: str, password: str):
        u = self.repo.get_by_username(username)
        if u and verify_password(password, u.password_hash):
            return u
        return None

    def register_if_missing(self, username: str, password: str):
        if self.repo.get_by_username(username):
            return None
        return self.repo.create(username, hash_password(password))


class ProjectService:
    def __init__(self, repo: ProjectRepo):
        self.repo = repo

    def list_for(self, user_id: int):
        return self.repo.list_for_user(user_id)

    def create_for(self, user_id: int, name: str):
        name = (name or "").strip()
        if not name:
            raise ValueError("프로젝트 이름은 필수입니다.")
        return self.repo.create(name, user_id)

    def get_owned(self, project_id: int, user_id: int):
        p = self.repo.get(project_id)
        if p is None or p.owner_id != user_id:
            return None
        return p


class TodoService:
    def __init__(self, repo: TodoRepo):
        self.repo = repo

    def add(self, project_id: int, title: str):
        title = (title or "").strip()
        if not title:
            raise ValueError("할 일 제목은 필수입니다.")
        return self.repo.create(project_id, title)

    def toggle(self, todo_id: int):
        return self.repo.toggle_status(todo_id)
