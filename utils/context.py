"""
Conversation memory with token budgeting.

History is trimmed in whole blocks so the API never sees a broken sequence:
an assistant message that made tool calls is always kept or dropped together
with all of its tool results. The latest user request is always kept, so the
model never loses sight of what it was asked to do.
"""
import json
from typing import Any, Dict, List, Optional

# Hard cap on a single tool result. Anything bigger is cut, so one huge
# file read can't push the rest of the conversation out of the window.
MAX_TOOL_RESULT_CHARS = 24_000


def _assistant_dict(message: Any) -> Dict[str, Any]:
    """Convert an SDK assistant message (or a dict) into a plain API dict."""
    if isinstance(message, dict):
        return message

    tool_calls = [
        {
            "id": tc.id,
            "type": "function",
            "function": {
                "name": tc.function.name,
                "arguments": tc.function.arguments or "{}",
            },
        }
        for tc in (message.tool_calls or [])
    ]
    msg: Dict[str, Any] = {"role": "assistant", "content": message.content}
    if tool_calls:
        msg["tool_calls"] = tool_calls
    return msg


class ContextManager:
    def __init__(self, system_prompt: Dict[str, str], model_limit: int = 131072, max_output: int = 8192):
        """
        Args:
            system_prompt: The persona definition.
            model_limit: Hard limit of the model, in tokens.
            max_output: Tokens reserved for the reply.
        """
        self.system_prompt = system_prompt
        # History budget: (model limit - output reserve) minus a 5% safety buffer
        self.safe_token_limit = int((model_limit - max_output) * 0.95)
        self.max_tool_chars = min(MAX_TOOL_RESULT_CHARS, max(1_000, self.safe_token_limit * 2))
        self.messages: List[Dict[str, Any]] = [system_prompt]

    # ── Adding messages ────────────────────────────────────────────

    def add_message(self, role: str, content: str, tool_call_id: Optional[str] = None):
        content = str(content)
        if role == "tool" and len(content) > self.max_tool_chars:
            content = (
                content[: self.max_tool_chars]
                + f"\n...[tool result truncated: {len(content)} chars total]"
            )
        msg: Dict[str, Any] = {"role": role, "content": content}
        if tool_call_id:
            msg["tool_call_id"] = tool_call_id
        self.messages.append(msg)

    def add_tool_calls(self, message_object: Any):
        self.messages.append(_assistant_dict(message_object))

    # ── Budgeting ──────────────────────────────────────────────────

    def _estimate_tokens(self, msg: Any) -> int:
        """Rough estimate: ~4 characters per token, including tool-call arguments."""
        if isinstance(msg, dict):
            text = json.dumps(msg, ensure_ascii=False, default=str)
        else:
            text = str(msg)
        return len(text) // 4 + 4

    def _blocks(self, history: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """Group history so tool results stay with the assistant message that requested them."""
        blocks: List[List[Dict[str, Any]]] = []
        for msg in history:
            if msg.get("role") == "tool" and blocks and (
                blocks[-1][0].get("tool_calls") or blocks[-1][0].get("role") == "tool"
            ):
                blocks[-1].append(msg)
            else:
                blocks.append([msg])
        return blocks

    def get_messages(self) -> List[Dict[str, Any]]:
        """
        Returns history that fits within the context window.

        Always kept: the system prompt, the latest user request (and any
        system notes just before it), and the newest block. Older blocks are
        added newest-first while they fit.
        """
        history = self.messages[1:]

        # The current request: the last user message, plus any system notes
        # (e.g. orchestrator context for workers) that directly precede it.
        last_user = max((i for i, m in enumerate(history) if m.get("role") == "user"), default=None)
        if last_user is None:
            pinned_start = len(history)
        else:
            pinned_start = last_user
            while pinned_start > 0 and history[pinned_start - 1].get("role") == "system":
                pinned_start -= 1
        pinned = history[pinned_start:last_user + 1] if last_user is not None else []
        after = history[last_user + 1:] if last_user is not None else history

        budget = self.safe_token_limit
        budget -= self._estimate_tokens(self.system_prompt)
        budget -= sum(self._estimate_tokens(m) for m in pinned)

        # Work done since the request, newest first, in whole blocks.
        kept_after: List[Dict[str, Any]] = []
        for i, block in enumerate(reversed(self._blocks(after))):
            cost = sum(self._estimate_tokens(m) for m in block)
            if i > 0 and cost > budget:
                break       # always keep the newest block, even if it is large
            budget -= cost
            kept_after = block + kept_after
        dropped_after = len(kept_after) < len(after)

        # Earlier conversation, only if everything since the request fit.
        kept_before: List[Dict[str, Any]] = []
        if not dropped_after:
            for block in reversed(self._blocks(history[:pinned_start])):
                cost = sum(self._estimate_tokens(m) for m in block)
                if cost > budget:
                    break
                budget -= cost
                kept_before = block + kept_before

        return [self.system_prompt] + kept_before + pinned + kept_after

    def clear(self):
        self.messages = [self.system_prompt]
