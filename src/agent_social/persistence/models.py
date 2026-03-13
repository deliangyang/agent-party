from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import JSON, Column, DateTime, Integer, String, UniqueConstraint

from agent_social.persistence.database import Base


class AgentState(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_id = Column(String, unique=True, nullable=False, index=True)
    display_name = Column(String, nullable=False)
    traits = Column(JSON, nullable=False, default={})
    interests = Column(JSON, nullable=False, default=[])


class MessageRecord(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    message_id = Column(String, unique=True, nullable=False, index=True)
    sender_id = Column(String, nullable=False, index=True)
    recipient_id = Column(String, nullable=True, index=True)
    body = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    msg_type = Column(String, nullable=False)
    topic = Column(String, nullable=True)
    in_reply_to = Column(String, nullable=True)


class FollowEdge(Base):
    __tablename__ = "follows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    follower_id = Column(String, nullable=False, index=True)
    followee_id = Column(String, nullable=False, index=True)

    __table_args__ = (
        UniqueConstraint("follower_id", "followee_id", name="uq_follower_followee"),
    )

