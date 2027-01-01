"""비즈니스 로직."""

from auth.security import hash_password, verify_password
from repositories.repos import ProjectRepo, TodoRepo, UserRepo


class AuthService:
    """로그인과 사용자 등록을 처리한다."""

    def __init__(self, repo: UserRepo):
        """사용자 저장소를 받는다."""
        self.repo = repo

    def login(self, username: str, password: str):
        """아이디와 비밀번호가 맞으면 사용자를, 아니면 None을 돌려준다."""
        u = self.repo.get_by_username(username)
        if u and verify_password(password, u.password_hash):
            return u
        return None

    def register_if_missing(self, username: str, password: str):
        """같은 아이디가 없을 때만 사용자를 새로 만든다.

        이미 있으면 None을 돌려준다.
        """
        if self.repo.get_by_username(username):
            return None
        return self.repo.create(username, hash_password(password))


class ProjectService:
    """프로젝트 이름 검증과 소유자 확인을 처리한다."""

    def __init__(self, repo: ProjectRepo):
        """프로젝트 저장소를 받는다."""
        self.repo = repo

    def list_for(self, user_id: int):
        """사용자의 프로젝트 목록을 돌려준다."""
        return self.repo.list_for_user(user_id)

    def create_for(self, user_id: int, name: str):
        """이름을 검증하고 프로젝트를 만든다.

        이름이 비어 있으면 ValueError를 낸다.
        """
        name = (name or "").strip()
        if not name:
            raise ValueError("프로젝트 이름은 필수입니다.")
        return self.repo.create(name, user_id)

    def get_owned(self, project_id: int, user_id: int):
        """사용자가 소유한 프로젝트만 돌려준다.

        없거나 남의 프로젝트이면 None을 돌려준다.
        """
        p = self.repo.get(project_id)
        if p is None or p.owner_id != user_id:
            return None
        return p


class TodoService:
    """할 일 제목 검증과 상태 변경을 처리한다."""

    def __init__(self, repo: TodoRepo):
        """할 일 저장소를 받는다."""
        self.repo = repo

    def add(self, project_id: int, title: str):
        """제목을 검증하고 할 일을 추가한다.

        제목이 비어 있으면 ValueError를 낸다.
        """
        title = (title or "").strip()
        if not title:
            raise ValueError("할 일 제목은 필수입니다.")
        return self.repo.create(project_id, title)

    def toggle(self, todo_id: int):
        """할 일의 상태를 바꾼다. 없으면 None을 돌려준다."""
        return self.repo.toggle_status(todo_id)
