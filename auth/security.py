"""세션 기반 인증 + bcrypt 비밀번호 해싱."""

import bcrypt
from fastapi import Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from models.entities import User


def hash_password(pw: str) -> str:
    # bcrypt: 자동 솔트 + cost 12. 72바이트 초과는 잘라야 함 (bcrypt 한계).
    pw_bytes = pw.encode("utf-8")[:72]
    return bcrypt.hashpw(pw_bytes, bcrypt.gensalt(rounds=12)).decode("utf-8")


def verify_password(pw: str, hashed: str) -> bool:
    try:
        pw_bytes = pw.encode("utf-8")[:72]
        return bcrypt.checkpw(pw_bytes, hashed.encode("utf-8"))
    except (ValueError, TypeError):
        # 해시 포맷 깨짐
        return False


def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.query(User).filter(User.id == user_id).first()
