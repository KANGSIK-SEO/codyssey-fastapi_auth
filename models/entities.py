"""ORM 모델 — User, Project, Todo (1:N 두 개 + 양방향).

도메인: 할 일 관리 (User → Project → Todo).
- User 1:N Project (한 사용자가 여러 프로젝트)
- Project 1:N Todo (한 프로젝트에 여러 할 일)
- 상태 변경 로직: Todo.status (todo → done / 토글)
"""

from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    """로그인하는 사용자."""

    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)

    # 양방향: User.projects ↔ Project.owner
    projects = relationship(
        "Project",
        back_populates="owner",
        # 사용자 삭제 시 그 사람의 프로젝트도 모두 삭제. 데이터 고립 방지.
        cascade="all, delete-orphan",
    )


class Project(Base):
    """사용자가 소유하는 프로젝트."""

    __tablename__ = "project"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    owner_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    owner = relationship("User", back_populates="projects")
    # Project 삭제 시 그 안의 Todo도 함께 삭제 (자식이 부모 없이 존재 불가).
    todos = relationship(
        "Todo",
        back_populates="project",
        cascade="all, delete-orphan",
    )


class Todo(Base):
    """프로젝트에 속한 할 일."""

    __tablename__ = "todo"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("project.id"), nullable=False)
    title = Column(String, nullable=False)
    status = Column(String, nullable=False, default="todo")  # todo | done

    project = relationship("Project", back_populates="todos")
