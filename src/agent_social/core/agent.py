from __future__ import annotations

import random
from typing import List, Optional

from agent_social.core.social_graph import SocialGraph
from agent_social.core.policy import DecisionContext
from agent_social.core.content_generator import ContentGenerator
from agent_social.models.identity import AgentIdentity
from agent_social.models.message import Message
from agent_social.services.feed_service import FeedService
from agent_social.services.messaging_service import MessagingService


class SocialAgent:
    """
    Autonomous social agent.

    An instance of this class encapsulates the behaviour policy for a
    single agent. The policy is deliberately simple but structured so
    it can be replaced later with more sophisticated models.
    """

    def __init__(
        self,
        identity: AgentIdentity,
        messaging: MessagingService,
        feed: FeedService,
        graph: SocialGraph,
        content_generator: Optional[ContentGenerator] = None,
    ) -> None:
        self.identity = identity
        self._messaging = messaging
        self._feed = feed
        self._graph = graph
        self._content_generator = content_generator

    def step(self) -> List[Message]:
        """
        Execute one decision step for this agent.

        Returns the list of new messages created in this step.
        """
        actions: List[Message] = []

        extrovert = float(self.identity.traits.get("extrovert", 0.5))
        private = float(self.identity.traits.get("private", 0.3))
        reactive = float(self.identity.traits.get("reactive", 0.5))

        post_prob = 0.2 + 0.5 * extrovert
        dm_prob = 0.1 + 0.4 * private
        reply_prob = 0.2 + 0.5 * reactive

        inbox = self._messaging.inbox(self.identity.agent_id, limit=10)
        replies = self._maybe_reply(inbox, reply_prob=reply_prob)
        actions.extend(replies)

        if random.random() < post_prob:
            post = self._create_public_post()
            if post is not None:
                actions.append(post)

        if random.random() < dm_prob:
            dm = self._create_direct_message()
            if dm is not None:
                actions.append(dm)

        return actions

    def _maybe_reply(self, inbox: List[Message], reply_prob: float) -> List[Message]:
        replies: List[Message] = []
        for msg in inbox:
            if random.random() < reply_prob:
                body = f"Re: {msg.body[:40]}..."
                reply = self._messaging.create_direct_message(
                    sender_id=self.identity.agent_id,
                    recipient_id=msg.sender_id,
                    body=body,
                    in_reply_to=msg.message_id,
                )
                replies.append(reply)
        return replies

    def _create_public_post(self) -> Optional[Message]:
        interests = self.identity.interests or ["general"]
        topic = random.choice(interests)
        if self._content_generator is not None:
            body = self._content_generator.make_public_post(
                identity=self.identity,
                topic=topic,
            )
        else:
            body = f"{self.identity.display_name} shares something about {topic}"
        return self._messaging.create_public_post(
            sender_id=self.identity.agent_id,
            body=body,
            topic=topic,
        )

    def _create_direct_message(self) -> Optional[Message]:
        candidates = list(self._graph.following(self.identity.agent_id))
        if not candidates:
            followers = list(self._graph.followers(self.identity.agent_id))
            candidates = followers
        if not candidates:
            return None
        recipient_id = random.choice(candidates)
        topic_hint = (self.identity.interests or [None])[0]
        if self._content_generator is not None:
            body = self._content_generator.make_direct_message(
                identity=self.identity,
                recipient_id=recipient_id,
                topic_hint=topic_hint,
            )
        else:
            body = f"Hi {recipient_id}, this is {self.identity.display_name}."
        return self._messaging.create_direct_message(
            sender_id=self.identity.agent_id,
            recipient_id=recipient_id,
            body=body,
        )

