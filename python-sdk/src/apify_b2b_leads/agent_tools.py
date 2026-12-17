"""AI Agent Tool Kit: OpenAI, Anthropic, LangChain, CrewAI & FastMCP tool generators."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Mapping

from .catalog import ACTORS, ActorSpec, get_actor
from .client import B2BLeadsClient


def _resolve_specs(actors: Iterable[str] | None) -> list[ActorSpec]:
    if actors is None:
        return list(ACTORS)
    return [get_actor(identifier) for identifier in actors]


def _tool_description(spec: ActorSpec) -> str:
    return (
        f"{spec.description} "
        f"(Apify Actor: {spec.actor_id}, ${spec.price_per_item_usd:.4f}/item, {spec.store_url})"
    )


def get_openai_tools(actors: Iterable[str] | None = None) -> list[dict[str, Any]]:
    """Generate OpenAI Function Calling / Assistants / Agents SDK tool definitions.

    Returns a list of ``{"type": "function", "function": {...}}`` dicts for all 150 Actors
    (or a filtered subset).
    """
    tools: list[dict[str, Any]] = []
    for spec in _resolve_specs(actors):
        tools.append(
            {
                "type": "function",
                "function": {
                    "name": spec.tool_name,
                    "description": _tool_description(spec),
                    "parameters": spec.input_schema,
                },
            }
        )
    return tools


def get_anthropic_tools(actors: Iterable[str] | None = None) -> list[dict[str, Any]]:
    """Generate Anthropic Claude Tool Use schemas for all 150 Actors."""
    return [
        {
            "name": spec.tool_name,
            "description": _tool_description(spec),
            "input_schema": spec.input_schema,
        }
        for spec in _resolve_specs(actors)
    ]


@dataclass(frozen=True)
class AgentTool:
    """Framework-agnostic callable tool compatible with LangChain, CrewAI & custom Agents."""

    name: str
    slug: str
    description: str
    args_schema: dict[str, Any]
    func: Callable[..., list[dict[str, Any]]]

    def run(self, **kwargs: Any) -> list[dict[str, Any]]:
        """Execute the underlying Apify Actor with keyword arguments."""
        return self.func(**kwargs)

    def invoke(self, tool_input: str | Mapping[str, Any]) -> list[dict[str, Any]]:
        """LangChain-style ``invoke`` accepting either a JSON string or dict."""
        if isinstance(tool_input, str):
            parsed = json.loads(tool_input) if tool_input.strip() else {}
            if not isinstance(parsed, dict):
                raise ValueError("JSON tool_input must decode to an object.")
            return self.func(**parsed)
        return self.func(**dict(tool_input))

    def to_openai_schema(self) -> dict[str, Any]:
        """Return OpenAI function-calling schema for this single tool."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.args_schema,
            },
        }


def build_agent_tools(
    client: B2BLeadsClient,
    actors: Iterable[str] | None = None,
) -> list[AgentTool]:
    """Build zero-dependency callable ``AgentTool`` wrappers bound to ``client``."""
    tools: list[AgentTool] = []
    for spec in _resolve_specs(actors):
        def _make_runner(actor_slug: str) -> Callable[..., list[dict[str, Any]]]:
            def _runner(**kwargs: Any) -> list[dict[str, Any]]:
                return client.run_actor(actor_slug, kwargs)

            _runner.__name__ = spec.tool_name
            _runner.__doc__ = _tool_description(spec)
            return _runner

        tools.append(
            AgentTool(
                name=spec.tool_name,
                slug=spec.slug,
                description=_tool_description(spec),
                args_schema=spec.input_schema,
                func=_make_runner(spec.slug),
            )
        )
    return tools


def build_langchain_tools(
    client: B2BLeadsClient,
    actors: Iterable[str] | None = None,
) -> list[Any]:
    """Return ``langchain_core.tools.StructuredTool`` objects if installed, else ``AgentTool``s."""
    agent_tools = build_agent_tools(client, actors=actors)
    try:
        from langchain_core.tools import StructuredTool  # type: ignore[import-not-found]
    except ImportError:
        return agent_tools

    return [
        StructuredTool.from_function(
            func=tool.func,
            name=tool.name,
            description=tool.description,
        )
        for tool in agent_tools
    ]


def build_crewai_tools(
    client: B2BLeadsClient,
    actors: Iterable[str] | None = None,
) -> list[Any]:
    """Return CrewAI-compatible tools (uses ``AgentTool`` when ``crewai`` is not installed)."""
    return build_agent_tools(client, actors=actors)


def dispatch_tool_call(
    client: B2BLeadsClient,
    tool_name: str,
    arguments: str | Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Execute an OpenAI/Anthropic tool call by ``tool_name`` (method name or Actor slug)."""
    spec = get_actor(tool_name)
    if isinstance(arguments, str):
        parsed = json.loads(arguments) if arguments.strip() else {}
        if not isinstance(parsed, dict):
            raise ValueError("Tool call arguments JSON must decode to a JSON object.")
        payload: dict[str, Any] = parsed
    else:
        payload = dict(arguments)
    return client.run_actor(spec.slug, payload)


def register_fastmcp_tools(
    mcp_server: Any,
    client: B2BLeadsClient | None = None,
    actors: Iterable[str] | None = None,
) -> list[str]:
    """Register all 150 (or selected) Apify Actor tools on a FastMCP server instance.

    Expects ``mcp_server.tool(name=..., description=...)`` decorator support.
    Returns the list of registered tool names.
    """
    registered: list[str] = []
    for spec in _resolve_specs(actors):
        def _make_mcp_fn(actor_slug: str) -> Callable[[dict[str, Any] | None], list[dict[str, Any]]]:
            def _mcp_tool(actor_input: dict[str, Any] | None = None) -> list[dict[str, Any]]:
                active_client = client or B2BLeadsClient()
                return active_client.run_actor(actor_slug, actor_input or {})

            _mcp_tool.__name__ = spec.tool_name
            _mcp_tool.__doc__ = _tool_description(spec)
            return _mcp_tool

        decorator = mcp_server.tool(name=spec.tool_name, description=_tool_description(spec))
        decorator(_make_mcp_fn(spec.slug))
        registered.append(spec.tool_name)
    return registered
