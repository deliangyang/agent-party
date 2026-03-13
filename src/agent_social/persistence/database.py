from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


def get_engine(db_path: str | None = None):
    if db_path is None:
        db_path = str(Path("agent_social.db").absolute())
    url = f"sqlite:///{db_path}"
    return create_engine(url, echo=False, future=True)


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())

