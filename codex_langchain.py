from __future__ import annotations

from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from codex_chat import run_codex_prompt


def _message_content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            else:
                parts.append(str(item))
        return "\n".join(parts)
    return str(content)


def messages_to_prompt(messages: list[BaseMessage]) -> str:
    if len(messages) == 1 and messages[0].type == "human":
        return _message_content_to_text(messages[0].content)

    lines: list[str] = []
    role_labels = {
        "system": "System",
        "human": "User",
        "ai": "Assistant",
    }
    for message in messages:
        role = role_labels.get(message.type, message.type)
        content = _message_content_to_text(message.content)
        lines.append(f"{role}: {content}")
    return "\n\n".join(lines)


class ChatCodex(BaseChatModel):
    """LangChain chat model wrapper around the local Codex CLI."""

    model: str = "gpt-5.4-mini"
    timeout: int = 60

    @property
    def _llm_type(self) -> str:
        return "codex-cli"

    @property
    def _identifying_params(self) -> dict[str, Any]:
        return {
            "model": self.model,
            "timeout": self.timeout,
        }

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any | None = None,
        **kwargs: Any,
    ) -> ChatResult:
        prompt = messages_to_prompt(messages)
        text = run_codex_prompt(
            prompt,
            model=kwargs.get("model", self.model),
            timeout=kwargs.get("timeout", self.timeout),
        )

        if stop:
            text = _truncate_at_stop(text, stop)

        generation = ChatGeneration(message=AIMessage(content=text))
        return ChatResult(generations=[generation])


def _truncate_at_stop(text: str, stop: list[str]) -> str:
    indexes = [text.find(token) for token in stop if token and token in text]
    if not indexes:
        return text
    return text[: min(indexes)]
