"""Convert MCP tools to LangChain tools."""

from __future__ import annotations

import json
from typing import Any

from langchain_core.tools import StructuredTool
from mcp import ClientSession
from pydantic import BaseModel, Field, create_model

from ..logging_config import get_logger


logger = get_logger("mcp.tools")


def _has_array_option(prop_schema: dict[str, Any]) -> bool:
    """Return True if the property schema allows an array value."""
    if prop_schema.get("type") == "array":
        return True
    for sub in prop_schema.get("anyOf", []):
        if sub.get("type") == "array":
            return True
    return False


def _extract_array_item_type(prop_schema: dict[str, Any]) -> type:
    """Extract the item type for an array property (including anyOf arrays)."""
    candidates = [prop_schema] + list(prop_schema.get("anyOf", []))
    for candidate in candidates:
        if candidate.get("type") == "array":
            return _schema_type_to_python(candidate.get("items", {}))
    return str


def _extract_base_type(prop_schema: dict[str, Any]) -> type:
    """Extract the non-null base Python type from a property schema."""
    # Direct type
    if "type" in prop_schema:
        return _schema_type_to_python(prop_schema)

    # anyOf: pick the non-null branch
    any_of = prop_schema.get("anyOf", [])
    non_null = [s for s in any_of if s.get("type") != "null"]
    if not non_null:
        return str

    # If one branch is array, use the array item type but return list type
    if any(s.get("type") == "array" for s in non_null):
        return _extract_array_item_type(prop_schema)

    # Prefer enum string over number, etc.
    for s in non_null:
        if s.get("type") == "string":
            return str
    return _schema_type_to_python(non_null[0])


def _build_tool_fn(session: ClientSession, name: str, schema: dict[str, Any]):
    """Return a callable that invokes an MCP tool via the active session."""

    array_fields = {
        prop_name
        for prop_name, prop_schema in schema.get("properties", {}).items()
        if _has_array_option(prop_schema)
    }

    async def run(**kwargs: Any) -> str:
        logger.debug("MCP tool call raw input: %s kwargs=%s", name, kwargs)

        # Some models pass a single value for array fields; normalize to list.
        for field in array_fields:
            value = kwargs.get(field)
            if value is None:
                kwargs.pop(field, None)
            elif not isinstance(value, list):
                kwargs[field] = [value]

        if kwargs:
            logger.info("MCP tool call normalized input: %s kwargs=%s", name, kwargs)

        result = await session.call_tool(name, kwargs)

        content_parts = []
        for item in result.content:
            if hasattr(item, "text"):
                content_parts.append(item.text)

        text = "\n".join(content_parts)
        logger.info(
            "MCP tool call result: %s is_error=%s result_length=%d preview=%s",
            name,
            result.isError,
            len(text),
            text[:500],
        )
        if result.isError:
            return f"Tool error: {text}"
        return text

    return run


def _json_schema_to_pydantic(schema: dict[str, Any]) -> type[BaseModel]:
    """Convert a simple JSON schema to a Pydantic model for StructuredTool."""
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))

    fields: dict[str, Any] = {}
    for prop_name, prop_schema in properties.items():
        is_array = _has_array_option(prop_schema)
        base_type = _extract_base_type(prop_schema)
        description = prop_schema.get("description", "")

        # For array fields, accept a single value or a list so the LLM can pass
        # either, then we normalize to a list before calling MCP.
        if is_array:
            prop_type = base_type | list[base_type]
            if description:
                description += " "
            description += "Pass as a single value or a list."
        else:
            prop_type = base_type

        if prop_name in required:
            fields[prop_name] = (prop_type, Field(..., description=description))
        else:
            default = prop_schema.get("default", None)
            fields[prop_name] = (
                prop_type | None,
                Field(default=default, description=description),
            )

    if not fields:
        fields["_dummy"] = (str | None, Field(default=None))

    return create_model("ToolInput", **fields)


def _schema_type_to_python(prop_schema: dict[str, Any]) -> type:
    """Map JSON schema types to Python types."""
    type_ = prop_schema.get("type", "string")

    if type_ == "array":
        item_type = _schema_type_to_python(prop_schema.get("items", {}))
        return list[item_type]  # type: ignore[valid-type]
    if type_ == "integer":
        return int
    if type_ == "number":
        return float
    if type_ == "boolean":
        return bool
    return str


async def load_mcp_tools(
    session: ClientSession,
    allowed_tools: set[str] | None = None,
) -> list[StructuredTool]:
    """Load MCP tools from an active session and convert them to LangChain tools."""
    tools_result = await session.list_tools()
    tools: list[StructuredTool] = []

    for tool_info in tools_result.tools:
        name = tool_info.name
        if allowed_tools and name not in allowed_tools:
            continue

        description = tool_info.description or ""
        schema = tool_info.inputSchema or {}
        args_schema = _json_schema_to_pydantic(schema)

        tool = StructuredTool.from_function(
            name=name,
            description=description,
            coroutine=_build_tool_fn(session, name, schema),
            args_schema=args_schema,
            return_direct=False,
        )
        tools.append(tool)

    return tools
