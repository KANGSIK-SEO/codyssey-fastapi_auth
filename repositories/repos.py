"""데이터 접근 계층."""

from sqlalchemy.orm import Session

from models.entities import Project, Todo, User


class UserRepo:
    def __init__(self, db: Session):
        self.db = db

    def get_by_username(self, username: str):
        return self.db.query(User).filter(User.username == username).first()

    def create(self, username: str, password_hash: str):
        u = User(username=username, password_hash=password_hash)
        self.db.add(u)
        self.db.commit()
        self.db.refresh(u)
        return u


class ProjectRepo:
    def __init__(self, db: Session):
        self.db = db

    def list_for_user(self, user_id: int):
        return (
            self.db.query(Project)
            .filter(Project.owner_id == user_id)
            .order_by(Project.created_at.desc())
            .all()
        )

    def get(self, project_id: int):
        return self.db.query(Project).filter(Project.id == project_id).first()

    def create(self, name: str, owner_id: int):
        p = Project(name=name, owner_id=owner_id)
        self.db.add(p)
        self.db.commit()
        self.db.refresh(p)
        return p


class TodoRepo:
    def __init__(self, db: Session):
        self.db = db

    def get(self, todo_id: int):
        return self.db.query(Todo).filter(Todo.id == todo_id).first()

    def create(self, project_id: int, title: str):
        t = Todo(project_id=project_id, title=title, status="todo")
        self.db.add(t)
        self.db.commit()
        self.db.refresh(t)
        return t

    def toggle_status(self, todo_id: int):
        t = self.get(todo_id)
        if t is None:
            return None
        t.status = "done" if t.status == "todo" else "todo"
        self.db.commit()
        self.db.refresh(t)
        return t
