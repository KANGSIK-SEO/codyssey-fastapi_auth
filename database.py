"""DB 엔진/세션/Depends."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models.entities import Base

DATABASE_URL = "sqlite:///./database.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """모델에 맞는 테이블을 만든다. 이미 있으면 그대로 둔다."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """요청마다 DB 세션을 열어 주고, 요청이 끝나면 닫는다."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
