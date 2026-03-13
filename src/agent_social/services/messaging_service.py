from __future__ import annotations

from collections import defaultdict, deque
from datetime import datetime
from typing import Deque, DefaultDict, Iterable, List, Optional

from agent_social.models.message import Message, MessageType


class MessagingService:
    """
    In-memory messaging bus between agents.

    This service is intentionally simple: it holds all messages in memory
    and provides filtered views for agents and feeds.
    """

    def __init__(self) -> None:
        self._messages: List[Message] = []
        self._inbox_index: DefaultDict[str, Deque[str]] = defaultdict(deque)

    def _next_id(self) -> str:
        return f"msg_{len(self._messages) + 1}"

    def create_public_post(self, sender_id: str, body: str, topic: Optional[str] = None) -> Message:
        message = Message(
            message_id=self._next_id(),
            sender_id=sender_id,
            recipient_id=None,
            body=body,
            created_at=datetime.utcnow(),
            msg_type=MessageType.PUBLIC_POST,
            topic=topic,
        )
        self._store(message)
        return message

    def create_direct_message(
        self,
        sender_id: str,
        recipient_id: str,
        body: str,
        in_reply_to: Optional[str] = None,
    ) -> Message:
        message = Message(
            message_id=self._next_id(),
            sender_id=sender_id,
            recipient_id=recipient_id,
            body=body,
            created_at=datetime.utcnow(),
            msg_type=MessageType.DIRECT_MESSAGE if in_reply_to is None else MessageType.REPLY,
            in_reply_to=in_reply_to,
        )
        self._store(message)
        return message

    def _store(self, message: Message) -> None:
        self._messages.append(message)
        if message.recipient_id is not None:
            self._inbox_index[message.recipient_id].append(message.message_id)

    def inbox(self, agent_id: str, limit: int = 20) -> List[Message]:
        """
        Return the newest messages addressed to this agent.
        """
        ids = list(self._inbox_index.get(agent_id, []))[-limit:]
        return [m for m in self._messages if m.message_id in ids]

    def public_timeline(self, limit: int = 50) -> List[Message]:
        """
        Return global public posts, newest first.
        """
        posts = [m for m in self._messages if m.msg_type == MessageType.PUBLIC_POST]
        return sorted(posts, key=lambda m: m.created_at, reverse=True)[:limit]

    def messages_by_sender(self, sender_id: str) -> Iterable[Message]:
        return (m for m in self._messages if m.sender_id == sender_id)

    def all_messages(self) -> Iterable[Message]:
        return iter(self._messages)

