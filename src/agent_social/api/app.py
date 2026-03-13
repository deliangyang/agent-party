from __future__ import annotations

from typing import List

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from agent_social.persistence.database import Base, SessionLocal, get_engine
from agent_social.persistence.models import AgentState, MessageRecord


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_app() -> FastAPI:
    engine = get_engine()
    Base.metadata.create_all(bind=engine)

    app = FastAPI(title="Agent Social Network API")

    app.mount(
        "/web",
        StaticFiles(directory="src/agent_social/web", html=True),
        name="web",
    )

    @app.get("/agents")
    def list_agents(db: Session = Depends(get_db)) -> List[dict]:
        agents = db.query(AgentState).all()
        return [
            {
                "agent_id": a.agent_id,
                "display_name": a.display_name,
                "traits": a.traits,
                "interests": a.interests,
            }
            for a in agents
        ]

    @app.get("/messages")
    def list_messages(limit: int = 100, db: Session = Depends(get_db)) -> List[dict]:
        msgs = (
            db.query(MessageRecord)
            .order_by(MessageRecord.created_at.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "message_id": m.message_id,
                "sender_id": m.sender_id,
                "recipient_id": m.recipient_id,
                "body": m.body,
                "created_at": m.created_at.isoformat(),
                "msg_type": m.msg_type,
                "topic": m.topic,
                "in_reply_to": m.in_reply_to,
            }
            for m in msgs
        ]

    return app


app = create_app()

