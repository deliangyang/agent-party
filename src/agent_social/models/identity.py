from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(slots=True)
class AgentIdentity:
    """
    Immutable identity profile for an agent.

    Attributes:
        agent_id: Globally unique identifier for the agent.
        display_name: Human-readable label for logs and debugging.
        traits: High-level personality traits, e.g. {"extrovert": 0.8}.
        interests: Main topics of interest, in preference order.
    """

    agent_id: str
    display_name: str
    traits: Dict[str, float] = field(default_factory=dict)
    interests: List[str] = field(default_factory=list)

