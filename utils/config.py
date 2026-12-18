"""
Central configuration and shared dataclasses for Ouro.

Kept separate from main.py so that agents/worker.py and tools/spawn_agent.py
can import Config and AgentEvent without creating circular imports.
"""
import os
from dataclasses import dataclass
from typing import Any, Optional, Dict, List
from dotenv import load_dotenv

# Load .env file explicitly from the Ouro root directory
_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(_root_dir, ".env"))


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, "").strip() or default)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, "").strip() or default)
    except ValueError:
        return default


def _env_list(name: str) -> frozenset:
    return frozenset(x.strip() for x in os.getenv(name, "").split(",") if x.strip())


@dataclass(frozen=True)
class Config:
    # ── Inference Backend ──────────────────────────────────────────
    # Default: Cerebras (free tier, fast OpenAI-compatible inference, native
    # tool calling). Override OPENAI_BASE_URL / OPENAI_API_KEY in .env to
    # point at any other provider (HF Router, Groq, Together, Ollama, etc.).
    HF_TOKEN: str          = os.getenv("HF_TOKEN", "")
    OPENAI_BASE_URL: str   = os.getenv("OPENAI_BASE_URL", "https://api.cerebras.ai/v1")
    # Pick the key that matches the active backend. We check provider-specific
    # vars FIRST so a stray system-wide OPENAI_API_KEY (left over from another
    # tool) doesn't get sent to the wrong provider.
    OPENAI_API_KEY: str    = (
        (os.getenv("CEREBRAS_API_KEY", "") if "cerebras" in os.getenv("OPENAI_BASE_URL", "https://api.cerebras.ai/v1") else "")
        or (os.getenv("GROQ_API_KEY", "")  if "groq"     in os.getenv("OPENAI_BASE_URL", "") else "")
        or (os.getenv("HF_TOKEN", "")      if "huggingface" in os.getenv("OPENAI_BASE_URL", "") else "")
        or os.getenv("OPENAI_API_KEY", "")
        or os.getenv("CEREBRAS_API_KEY", "")
        or os.getenv("HF_TOKEN", "")
    )

    # Main model — zai-glm-4.6 on Cerebras (~1000 tokens/sec, strong native
    # tool-calling). Override via env var MODEL_ID to swap in any model your
    # Cerebras dashboard says you have access to, e.g.:
    #   "llama3.1-8b"
    #   "llama-3.3-70b"
    #   "qwen-3-32b"
    #   "qwen-3-coder-480b"
    MODEL_ID: str          = os.getenv("MODEL_ID", "zai-glm-4.6")

    PERSONA: str           = "coder"
    # Every limit below can be set in .env, so it can match the model in use.
    MODEL_CONTEXT_LIMIT: int = _env_int("OURO_CONTEXT_LIMIT", 64_000)   # model's context window, in tokens
    MAX_OUTPUT_TOKENS: int   = _env_int("OURO_MAX_OUTPUT_TOKENS", 8_192)
    TEMPERATURE: float       = _env_float("OURO_TEMPERATURE", 0.1)
    MAX_RETRIES: int         = 3
    RETRY_DELAY: int         = 2

    # ── Agentic Loop ───────────────────────────────────────────────
    MAX_AGENTIC_TURNS: int  = _env_int("OURO_MAX_TURNS", 60)          # model calls per request
    WORKER_MAX_TURNS: int   = _env_int("OURO_WORKER_MAX_TURNS", 30)   # same, for spawned workers
    MAX_PARALLEL_TOOLS: int = 4    # max concurrent tool executions

    # ── Tools ──────────────────────────────────────────────────────
    # Longest tool output the model sees; longer output keeps its start and end.
    MAX_TOOL_OUTPUT_CHARS: int = _env_int("OURO_MAX_TOOL_OUTPUT", 12_000)
    BASH_TIMEOUT_MS: int       = _env_int("OURO_BASH_TIMEOUT_MS", 120_000)
    # Comma-separated tool names to hide from the model, e.g. "web_search,fetch_url".
    DISABLED_TOOLS: frozenset  = _env_list("OURO_DISABLED_TOOLS")

    # ── Run logs ───────────────────────────────────────────────────
    # One JSONL file per session with every model call and tool call.
    # Set OURO_RUN_LOG_DIR=off to turn logging off.
    RUN_LOG_DIR: str = os.getenv("OURO_RUN_LOG_DIR", os.path.join(_root_dir, "runs"))




@dataclass
class AgentEvent:
    """
    Structured event payload yielded by Agent.chat() and consumed by the CLI.

    Types:
        tool_call   — agent is about to call a tool
        tool_result — tool has returned a result
        answer      — agent's final prose response (loop ends)
        error       — unrecoverable failure (loop ends)
        info        — informational message (progress, routing, etc.)
        question    — agent needs user input (via question_tool)
    """
    type: str
    content: Any
    tool_name: Optional[str] = None
    tool_id: Optional[str]   = None
    tool_args: Optional[Dict] = None
    answers: Optional[List]  = None   # populated by CLI after question events
