from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

from agent_social.core.agent import SocialAgent
from agent_social.core.social_graph import SocialGraph
from agent_social.core.topic_graph import TopicGraph
from agent_social.models.identity import AgentIdentity
from agent_social.models.message import Message
from agent_social.services.feed_service import FeedService
from agent_social.services.messaging_service import MessagingService
from agent_social.persistence.database import Base, get_engine, SessionLocal
from agent_social.persistence.repository import (
    upsert_agents,
    persist_messages,
    persist_social_graph_edges,
)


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

        engine = get_engine()
        Base.metadata.create_all(bind=engine)

        for _ in range(steps):
            step_messages: List[Message] = []
            for agent in self._agents:
                events = agent.step()
                count = len(events)
                total_messages += count
                messages_per_agent[agent.identity.agent_id] = (
                    messages_per_agent.get(agent.identity.agent_id, 0) + count
                )
                step_messages.extend(events)

            with SessionLocal() as session:
                upsert_agents(session, (a.identity for a in self._agents))
                persist_messages(session, step_messages)
                session.commit()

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
    topic_graph = TopicGraph()

    all_topics = ["tech", "music", "art", "sports", "science"]

    identities: List[AgentIdentity] = []
    for idx in range(agent_count):
        agent_id = f"agent_{idx + 1}"

        extrovert = max(0.0, min(1.0, 0.2 + 0.15 * idx))
        private = max(0.0, min(1.0, 0.8 - 0.1 * idx))
        reactive = 0.3 + 0.05 * (idx % 5)

        interests = [all_topics[(idx + j) % len(all_topics)] for j in range(2)]

        identity = AgentIdentity(
            agent_id=agent_id,
            display_name=f"Agent {idx + 1}",
            traits={
                "extrovert": extrovert,
                "private": private,
                "reactive": reactive,
            },
            interests=interests,
        )
        identities.append(identity)
        topic_graph.register_agent(agent_id=agent_id, topics=interests)

    graph.add_default_edges([i.agent_id for i in identities])

    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        persist_social_graph_edges(session, graph.edges())
        session.commit()
    feed = FeedService(messaging=messaging, graph=graph, topic_graph=topic_graph)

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

