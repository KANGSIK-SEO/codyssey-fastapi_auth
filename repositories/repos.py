"""데이터 접근 계층."""

from sqlalchemy.orm import Session

from models.entities import Project, Todo, User


class UserRepo:
    """사용자 테이블을 조회하고 저장한다."""

    def __init__(self, db: Session):
        """사용할 DB 세션을 받는다."""
        self.db = db

    def get_by_username(self, username: str):
        """아이디로 사용자를 조회하고, 없으면 None을 돌려준다."""
        return self.db.query(User).filter(User.username == username).first()

    def create(self, username: str, password_hash: str):
        """새 사용자를 저장하고 돌려준다."""
        u = User(username=username, password_hash=password_hash)
        self.db.add(u)
        self.db.commit()
        self.db.refresh(u)
        return u


class ProjectRepo:
    """프로젝트 테이블을 조회하고 저장한다."""

    def __init__(self, db: Session):
        """사용할 DB 세션을 받는다."""
        self.db = db

    def list_for_user(self, user_id: int):
        """사용자의 프로젝트를 최신순으로 조회한다."""
        return (
            self.db.query(Project)
            .filter(Project.owner_id == user_id)
            .order_by(Project.created_at.desc())
            .all()
        )

    def get(self, project_id: int):
        """번호로 프로젝트를 조회하고, 없으면 None을 돌려준다."""
        return self.db.query(Project).filter(Project.id == project_id).first()

    def create(self, name: str, owner_id: int):
        """새 프로젝트를 저장하고 돌려준다."""
        p = Project(name=name, owner_id=owner_id)
        self.db.add(p)
        self.db.commit()
        self.db.refresh(p)
        return p


class TodoRepo:
    """할 일 테이블을 조회하고 저장한다."""

    def __init__(self, db: Session):
        """사용할 DB 세션을 받는다."""
        self.db = db

    def get(self, todo_id: int):
        """번호로 할 일을 조회하고, 없으면 None을 돌려준다."""
        return self.db.query(Todo).filter(Todo.id == todo_id).first()

    def create(self, project_id: int, title: str):
        """새 할 일을 todo 상태로 저장하고 돌려준다."""
        t = Todo(project_id=project_id, title=title, status="todo")
        self.db.add(t)
        self.db.commit()
        self.db.refresh(t)
        return t

    def toggle_status(self, todo_id: int):
        """할 일의 상태를 todo와 done 사이에서 바꾼다.

        할 일이 없으면 None을 돌려준다.
        """
        t = self.get(todo_id)
        if t is None:
            return None
        t.status = "done" if t.status == "todo" else "todo"
        self.db.commit()
        self.db.refresh(t)
        return t
