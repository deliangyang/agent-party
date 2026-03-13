from __future__ import annotations

import abc
from typing import List, Protocol

from agent_social.models.identity import AgentIdentity
from agent_social.models.message import Message


class DecisionPolicy(Protocol):
    """
    Behaviour policy interface for an agent.

    This abstraction allows plugging in different implementations,
    e.g. heuristic, LLM-backed, reinforcement learning, etc.
    """

    def decide(self, context: "DecisionContext") -> List[Message]:
        ...


class DecisionContext:
    """
    Read-only view of everything a policy needs to make a decision.
    """

    def __init__(
        self,
        identity: AgentIdentity,
        inbox: List[Message],
    ) -> None:
        self.identity = identity
        self.inbox = inbox


class HeuristicPolicy(DecisionPolicy):
    """
    Current default heuristic based on simple personality traits.

    This mirrors the behaviour previously implemented directly inside
    `SocialAgent`, but lives in a separate, easily replaceable class.
    """

    def decide(self, context: DecisionContext) -> List[Message]:
        # This class is used by SocialAgent, which constructs the
        # messages using its own helpers; the policy only computes
        # probabilities, so the actual message creation remains there.
        # The concrete decision logic is still hosted on `SocialAgent`
        # for simplicity, but the interface is in place for future
        # LLM / RL strategies.
        raise NotImplementedError(
            "HeuristicPolicy is orchestrated by SocialAgent and should not be called directly."
        )

