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


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
CEREBRAS_BASE_URL = "https://api.cerebras.ai/v1"
DEFAULT_OPENROUTER_MODEL = "deepseek/deepseek-v4.1-flash"
DEFAULT_CEREBRAS_MODEL = "gpt-oss-120b"


def resolve_backend(env=None):
    """
    Work out (base_url, api_key, model_id) from environment variables.

    Provider, in order of precedence:
      1. OURO_PROVIDER=openrouter | cerebras
      2. OPENAI_BASE_URL, for any other OpenAI-compatible endpoint
      3. whichever key is set: OPENROUTER_API_KEY first, then CEREBRAS_API_KEY
      4. OpenRouter

    Model: OPENROUTER_MODEL (OpenRouter only), then MODEL_ID, then a default.
    OpenRouter model ids always contain a '/', so a MODEL_ID left over from
    another provider (e.g. 'gpt-oss-120b') is not sent to OpenRouter.
    """
    env = os.environ if env is None else env

    def get(name):
        return (env.get(name) or "").strip()

    provider = get("OURO_PROVIDER").lower()
    if provider == "openrouter":
        base = OPENROUTER_BASE_URL
    elif provider == "cerebras":
        base = CEREBRAS_BASE_URL
    elif get("OPENAI_BASE_URL"):
        base = get("OPENAI_BASE_URL")
    elif get("OPENROUTER_API_KEY"):
        base = OPENROUTER_BASE_URL
    elif get("CEREBRAS_API_KEY"):
        base = CEREBRAS_BASE_URL
    else:
        base = OPENROUTER_BASE_URL

    # Provider-specific keys first, so a stray OPENAI_API_KEY isn't sent to the wrong provider.
    if "openrouter.ai" in base:
        key = get("OPENROUTER_API_KEY") or get("OPENAI_API_KEY")
    elif "cerebras" in base:
        key = get("CEREBRAS_API_KEY") or get("OPENAI_API_KEY")
    elif "groq" in base:
        key = get("GROQ_API_KEY") or get("OPENAI_API_KEY")
    elif "huggingface" in base:
        key = get("HF_TOKEN") or get("OPENAI_API_KEY")
    else:
        key = get("OPENAI_API_KEY")

    if "openrouter.ai" in base:
        model = get("OPENROUTER_MODEL") or (get("MODEL_ID") if "/" in get("MODEL_ID") else "") or DEFAULT_OPENROUTER_MODEL
    elif "cerebras" in base:
        model = get("MODEL_ID") or DEFAULT_CEREBRAS_MODEL
    else:
        model = get("MODEL_ID") or DEFAULT_OPENROUTER_MODEL
    return base, key, model


_BASE_URL, _API_KEY, _MODEL_ID = resolve_backend()


def _env_order(name: str) -> tuple:
    return tuple(x.strip() for x in os.getenv(name, "").split(",") if x.strip())


@dataclass(frozen=True)
class Config:
    # ── Inference Backend ──────────────────────────────────────────
    # OpenRouter by default (one key, hundreds of models, cost reported on
    # every response). Cerebras and any other OpenAI-compatible endpoint
    # still work; see resolve_backend() above.
    HF_TOKEN: str          = os.getenv("HF_TOKEN", "")
    OPENAI_BASE_URL: str   = _BASE_URL
    OPENAI_API_KEY: str    = _API_KEY
    MODEL_ID: str          = _MODEL_ID
    IS_OPENROUTER: bool    = "openrouter.ai" in _BASE_URL
    # OpenRouter only: comma-separated hosts to use, in order, e.g. "deepinfra,together".
    # When set, OpenRouter won't fall back to other hosts, so every call runs the
    # same model build. Useful for fair comparisons.
    PROVIDER_ORDER: tuple  = _env_order("OURO_PROVIDER_ORDER")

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
