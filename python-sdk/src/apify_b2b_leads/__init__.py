"""Official Python SDK, CLI & AI Agent Tool Kit for ``murmuring_booth``'s 168 Apify Actors."""

from __future__ import annotations

from .agent_tools import (
    AgentTool,
    build_agent_tools,
    build_crewai_tools,
    build_langchain_tools,
    dispatch_tool_call,
    get_anthropic_tools,
    get_openai_tools,
    register_fastmcp_tools,
)
from .catalog import (
    ACTORS,
    ACTORS_BY_METHOD,
    ACTORS_BY_SLUG,
    APIFY_API_BASE_URL,
    APIFY_STORE_PROFILE_URL,
    APIFY_USERNAME,
    ActorSpec,
    CostEstimate,
    estimate_actor_cost,
    get_actor,
    list_actors,
)
from .client import (
    ApifyAPIError,
    ApifyAuthError,
    ApifyB2BLeadsError,
    ApifyRateLimitError,
    AsyncB2BLeadsClient,
    B2BLeadsClient,
)
from .exporters import (
    export_csv,
    export_jsonl,
    flatten_record,
    records_to_csv_string,
    records_to_jsonl_string,
)

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "APIFY_USERNAME",
    "APIFY_API_BASE_URL",
    "APIFY_STORE_PROFILE_URL",
    "ACTORS",
    "ACTORS_BY_SLUG",
    "ACTORS_BY_METHOD",
    "ActorSpec",
    "CostEstimate",
    "get_actor",
    "list_actors",
    "estimate_actor_cost",
    "B2BLeadsClient",
    "AsyncB2BLeadsClient",
    "ApifyB2BLeadsError",
    "ApifyAuthError",
    "ApifyRateLimitError",
    "ApifyAPIError",
    "flatten_record",
    "export_csv",
    "export_jsonl",
    "records_to_csv_string",
    "records_to_jsonl_string",
    "AgentTool",
    "get_openai_tools",
    "get_anthropic_tools",
    "build_agent_tools",
    "build_langchain_tools",
    "build_crewai_tools",
    "dispatch_tool_call",
    "register_fastmcp_tools",
]
