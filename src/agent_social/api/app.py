from __future__ import annotations

from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from agent_social.persistence.database import Base, SessionLocal, get_engine
from agent_social.persistence.models import AgentState, MessageRecord, FollowEdge
from pydantic import BaseModel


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

    class AgentUpdate(BaseModel):
        display_name: Optional[str] = None
        traits: Optional[dict] = None
        interests: Optional[list[str]] = None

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

    @app.put("/agents/{agent_id}")
    def update_agent(
        agent_id: str,
        payload: AgentUpdate,
        db: Session = Depends(get_db),
    ) -> dict:
        agent = (
            db.query(AgentState).filter(AgentState.agent_id == agent_id).one_or_none()
        )
        if agent is None:
            raise HTTPException(status_code=404, detail="Agent not found")
        if payload.display_name is not None:
            agent.display_name = payload.display_name
        if payload.traits is not None:
            agent.traits = payload.traits
        if payload.interests is not None:
            agent.interests = payload.interests
        db.commit()
        db.refresh(agent)
        return {
            "agent_id": agent.agent_id,
            "display_name": agent.display_name,
            "traits": agent.traits,
            "interests": agent.interests,
        }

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

    @app.get("/graph")
    def graph(db: Session = Depends(get_db)) -> dict:
        agents = db.query(AgentState).all()
        edges = db.query(FollowEdge).all()
        return {
            "nodes": [
                {
                    "agent_id": a.agent_id,
                }
                for a in agents
            ],
            "links": [
                {
                    "source": e.follower_id,
                    "target": e.followee_id,
                }
                for e in edges
            ],
        }

    return app


app = create_app()

