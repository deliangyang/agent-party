from __future__ import annotations

import os
from typing import Optional, Protocol

from openai import OpenAI

from agent_social.models.identity import AgentIdentity


class ContentGenerator(Protocol):
    """
    Strategy interface for generating human-like message content.

    Implementations can be heuristic, template based, or LLM backed.
    """

    def make_public_post(self, identity: AgentIdentity, topic: str) -> str: ...

    def make_direct_message(
        self,
        identity: AgentIdentity,
        recipient_id: str,
        topic_hint: Optional[str] = None,
    ) -> str: ...


class AiContentGenerator:
    """
    LLM-backed content generator using the OpenAI Python SDK.

    Requires the environment variable `OPENAI_API_KEY` to be set.
    """

    def __init__(
        self,
        model: str = "gpt-4.1-mini",
        system_prompt: Optional[str] = None,
    ) -> None:
        self._client = OpenAI()
        self._model = model
        self._system_prompt = (
            system_prompt
            or "You are an AI that writes short, friendly social messages for virtual agents."
        )

    def _complete(self, user_prompt: str, max_tokens: int = 64) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": self._system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
        )
        content = response.choices[0].message.content
        return content or ""

    def make_public_post(self, identity: AgentIdentity, topic: str) -> str:
        traits_desc = ", ".join(
            f"{k}={v:.2f}" for k, v in (identity.traits or {}).items()
        )
        user_prompt = (
            f"Write a very short social post (max 1 sentence) for an agent named "
            f"'{identity.display_name}'. The topic is '{topic}'. "
            f"Traits: {traits_desc or 'none'}."
        )
        return self._complete(user_prompt, max_tokens=48).strip()

    def make_direct_message(
        self,
        identity: AgentIdentity,
        recipient_id: str,
        topic_hint: Optional[str] = None,
    ) -> str:
        traits_desc = ", ".join(
            f"{k}={v:.2f}" for k, v in (identity.traits or {}).items()
        )
        topic_part = f" about '{topic_hint}'" if topic_hint else ""
        user_prompt = (
            f"Write a short, friendly direct message (max 1 sentence) from agent "
            f"'{identity.display_name}' to '{recipient_id}'{topic_part}. "
            f"Traits: {traits_desc or 'none'}."
        )
        return self._complete(user_prompt, max_tokens=48).strip()

