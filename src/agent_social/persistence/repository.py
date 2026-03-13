from __future__ import annotations

from typing import Iterable, List, Tuple

from sqlalchemy.orm import Session

from agent_social.models.identity import AgentIdentity
from agent_social.models.message import Message
from agent_social.persistence.models import AgentState, MessageRecord, FollowEdge


def upsert_agents(session: Session, identities: Iterable[AgentIdentity]) -> None:
    for identity in identities:
        existing = (
            session.query(AgentState)
            .filter(AgentState.agent_id == identity.agent_id)
            .one_or_none()
        )
        if existing is None:
            existing = AgentState(agent_id=identity.agent_id)
            session.add(existing)
        existing.display_name = identity.display_name
        existing.traits = identity.traits
        existing.interests = identity.interests


def persist_messages(session: Session, messages: Iterable[Message]) -> None:
    for msg in messages:
        if (
            session.query(MessageRecord)
            .filter(MessageRecord.message_id == msg.message_id)
            .first()
            is not None
        ):
            continue
        record = MessageRecord(
            message_id=msg.message_id,
            sender_id=msg.sender_id,
            recipient_id=msg.recipient_id,
            body=msg.body,
            created_at=msg.created_at,
            msg_type=msg.msg_type.name,
            topic=msg.topic,
            in_reply_to=msg.in_reply_to,
        )
        session.add(record)


def persist_social_graph_edges(
    session: Session, edges: Iterable[Tuple[str, str]]
) -> None:
    for follower_id, followee_id in edges:
        if follower_id == followee_id:
            continue
        exists = (
            session.query(FollowEdge)
            .filter(
                FollowEdge.follower_id == follower_id,
                FollowEdge.followee_id == followee_id,
            )
            .first()
        )
        if exists is not None:
            continue
        edge = FollowEdge(follower_id=follower_id, followee_id=followee_id)
        session.add(edge)

