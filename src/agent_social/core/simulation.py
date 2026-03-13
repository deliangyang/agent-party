from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

from agent_social.core.agent import SocialAgent
from agent_social.core.social_graph import SocialGraph
from agent_social.models.identity import AgentIdentity
from agent_social.models.message import Message
from agent_social.services.feed_service import FeedService
from agent_social.services.messaging_service import MessagingService


@dataclass
class SimulationResult:
    steps: int
    total_messages: int
    messages_per_agent: Dict[str, int]


class Simulation:
    """
    High level orchestrator for the multi-agent social simulation.
    """

    def __init__(self, agents: Iterable[SocialAgent]) -> None:
        self._agents = list(agents)

    def run(self, steps: int) -> SimulationResult:
        messages_per_agent: Dict[str, int] = {}
        total_messages = 0

        for _ in range(steps):
            for agent in self._agents:
                events = agent.step()
                count = len(events)
                total_messages += count
                messages_per_agent[agent.identity.agent_id] = (
                    messages_per_agent.get(agent.identity.agent_id, 0) + count
                )

        return SimulationResult(
            steps=steps,
            total_messages=total_messages,
            messages_per_agent=messages_per_agent,
        )


def build_default_simulation(agent_count: int) -> Simulation:
    """
    Construct a small but complete simulation with in-memory services.
    """
    messaging = MessagingService()
    graph = SocialGraph()

    identities: List[AgentIdentity] = []
    for idx in range(agent_count):
        agent_id = f"agent_{idx + 1}"
        identity = AgentIdentity(
            agent_id=agent_id,
            display_name=f"Agent {idx + 1}",
            traits={"extrovert": 0.5},
            interests=["tech", "music", "art"],
        )
        identities.append(identity)

    graph.add_default_edges([i.agent_id for i in identities])
    feed = FeedService(messaging=messaging, graph=graph)

    agents: List[SocialAgent] = []
    for identity in identities:
        agent = SocialAgent(
            identity=identity,
            messaging=messaging,
            feed=feed,
            graph=graph,
        )
        agents.append(agent)

    return Simulation(agents=agents)

