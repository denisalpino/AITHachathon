from typing import Any

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport


async def fetch_tools(
    mcp_client: Client[StreamableHttpTransport],
    include: list[str] = [],
    exclude: list[str] = []
) -> list[dict[str, Any]]:
    # Fetch list of availlable tools
    tools = await mcp_client.list_tools()
    tools_metadata: list[dict[str, Any]] = []

    # Normalize sets for fast lookup
    include_set = set(include) if include else None
    exclude_set = set(exclude) if exclude else None

    # Collect metadata about tools
    for tool in tools:
        # Apply include filter (if provided)
        if include_set is not None and tool.name not in include_set:
            continue
        # Apply exclude filter (if provided)
        if exclude_set is not None and tool.name in exclude_set:
            continue

        tools_metadata.append({
            "name": tool.name,
            "description": tool.description,
            "input_schema": tool.inputSchema,
        })

    return tools_metadata

def format_tools_description(tools: list[dict]) -> str:
    """
    Receives a list of dictionaries describing tools
    and returns a multi-line string in the specified format.
    """
    lines = []

    for idx, tool in enumerate(tools, start=1):
        name = tool.get("name", "")
        description = tool.get("description", "")
        input_schema = tool.get("input_schema", {})
        properties = input_schema.get("properties", {})
        required = input_schema.get("required", [])

        lines.append(f"{idx}. Название: {name}. Описание: {description}")
        lines.append("Аргументы:")
        for arg_name, arg_info in properties.items():
            arg_desc = arg_info.get("description", "")
            arg_type = arg_info.get("type", "")
            lines.append(f"- {arg_name} ({arg_type}) - {arg_desc}")
        lines.append(
            f"\nОбязательные аргументы: {', '.join(required) if required else '< none >'}\n"
        )

    return "\n".join(lines)