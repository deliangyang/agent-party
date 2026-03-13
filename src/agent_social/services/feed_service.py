from __future__ import annotations

from typing import Iterable, List

from agent_social.core.social_graph import SocialGraph
from agent_social.models.message import Message, MessageType
from agent_social.services.messaging_service import MessagingService


class FeedService:
    """
    Recommendation logic for an agent's timeline.

    For simplicity this feed is purely heuristic: it prioritises
    posts from followed agents, then global posts.
    """

    def __init__(self, messaging: MessagingService, graph: SocialGraph) -> None:
        self._messaging = messaging
        self._graph = graph

    def timeline_for(self, agent_id: str, limit: int = 20) -> List[Message]:
        following = self._graph.following(agent_id)
        candidates: List<Message] = []
        for msg in self._messaging.all_messages():
            if msg.msg_type != MessageType.PUBLIC_POST:
                continue
            if msg.sender_id in following:
                candidates.append(msg)
        if len(candidates) < limit:
            extra = [
                m
                for m in self._messaging.public_timeline(limit=limit * 2)
                if m not in candidates
            ]
            candidates.extend(extra)
        candidates.sort(key=lambda m: m.created_at, reverse=True)
        return candidates[:limit]

