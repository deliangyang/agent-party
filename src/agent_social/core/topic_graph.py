from __future__ import annotations

from collections import defaultdict
from typing import DefaultDict, Iterable, List, Set


class TopicGraph:
    """
    Bipartite-like index between topics and agents.

    It is not a social graph in the strict sense, but it allows
    building topic-centric sub-networks and querying which agents
    are active in a given topic.
    """

    def __init__(self) -> None:
        self._topic_members: DefaultDict[str, Set[str]] = defaultdict(set)

    def register_agent(self, agent_id: str, topics: Iterable[str]) -> None:
        for topic in topics:
            normalized = topic.lower().strip()
            if not normalized:
                continue;
            self._topic_members[normalized].add(agent_id)

    def members(self, topic: str) -> Set[str]:
        return set(self._topic_members.get(topic.lower().strip(), set()))

    def topics_for_agent(self, agent_id: str) -> List[str]:
        return [t for t, members in self._topic_members.items() if agent_id in members]

