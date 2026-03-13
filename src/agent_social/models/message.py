from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto
from typing import Optional


class MessageType(Enum):
    """Supported social message types."""

    PUBLIC_POST = auto()
    DIRECT_MESSAGE = auto()
    REPLY = auto()


@dataclass(slots=True)
class Message:
    """
    A social message exchanged between agents.

    Attributes:
        message_id: Unique identifier of this message.
        sender_id: Agent id of the creator.
        recipient_id: Target agent id for direct messages or replies.
                      For public posts this is None.
        body: Natural language content.
        created_at: Timestamp at message creation.
        msg_type: Channel / intent of the message.
        topic: Optional high-level topic label.
        in_reply_to: Optional id of the parent message.
    """

    message_id: str
    sender_id: str
    recipient_id: Optional[str]
    body: str
    created_at: datetime
    msg_type: MessageType
    topic: Optional[str] = None
    in_reply_to: Optional[str] = None
