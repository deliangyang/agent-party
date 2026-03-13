from __future__ import annotations

from collections import defaultdict
from typing import DefaultDict, Iterable, List, Set


class SocialGraph:
    """
    Lightweight directed social graph.

    The graph tracks who follows whom. It can be used both as a
    follower/following relation and as a friendship graph (if you
    enforce symmetry at a higher level).
    """

    def __init__(self) -> None:
        self._following: DefaultDict[str, Set[str]] = defaultdict(set)
        self._followers: DefaultDict[str, Set[str]] = defaultdict(set)

    def follow(self, follower_id: str, followee_id: str) -> None:
        """Create or preserve a directed follow edge."""
        if follower_id == followee_id:
            return
        self._following[follower_id].add(followee_id)
        self._followers[followee_id].add(follower_id)

    def unfollow(self, follower_id: str, followee_id: str) -> None:
        """Remove a directed follow edge if present."""
        self._following[follower_id].discard(followee_id)
        self._followers[followee_id].discard(follower_id)

    def following(self, agent_id: str) -> Set[str]:
        """Return the set of agents this agent follows."""
        return set(self._following.get(agent_id, set()))

    def followers(self, agent_id: str) -> Set[str]:
        """Return the set of agents that follow this agent."""
        return set(self._followers.get(agent_id, set()))

    def mutuals(self, agent_id: str) -> Set[str]:
        """Return the set of agents with mutual follow relation."""
        return self.following(agent_id) & self.followers(agent_id)

    def add_default_edges(self, agent_ids: Iterable[str]) -> None:
        """
        Optionally pre-seed the graph with weak connectivity, e.g. a ring.
        """
        ids = list(agent_ids)
        if len(ids) < 2:
            return
        for idx, agent_id in enumerate(ids):
            neighbor_id = ids[(idx + 1) % len(ids)]
            self.follow(agent_id, neighbor_id)

    def edges(self) -> List[tuple[str, str]]:
        """
        Return all directed follow edges as (follower_id, followee_id) pairs.
        """
        result: List[tuple[str, str]] = []
        for follower_id, followees in self._following.items():
            for followee_id in followees:
                result.append((follower_id, followee_id))
        return result

