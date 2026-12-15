from fastmcp import FastMCP

from mcp_servers.memory_service import (
    save_memory,
    get_memory,
    search_memory,
    update_memory,
    delete_memory,
    get_memory_tags,
    search_memories_by_tag,
    link_memories,
    get_memory_links,
    delete_memory_link,
    list_all_memories,
    list_all_tags,
    list_all_memory_links,
)

mcp = FastMCP("Memories MCP Server")


@mcp.tool()
def save_memory_tool(
    title: str,
    content: str,
    memory_type: str = "general",
    occured_at: str | None = None,
    importance: int = 3,
    tag: str | None = None
) -> int:
    """Save a memory with an optional tag. Memories sharing a tag are automatically linked."""

    return save_memory(
        title=title,
        content=content,
        memory_type=memory_type,
        occured_at=occured_at,
        importance=importance,
        tag=tag
    )


@mcp.tool()
def get_memory_tool(memory_id: int):
    """Retrieve a memory by its ID."""
    return get_memory(memory_id)


@mcp.tool()
def search_memory_tool(query: str, limit: int = 10):
    """Search memories by title or content."""
    return search_memory(query, limit)


@mcp.tool()
def update_memory_tool(
    memory_id: int,
    title: str | None = None,
    content: str | None = None,
    memory_type: str | None = None,
    occurred_at: str | None = None,
    importance: int | None = None
):
    """Update an existing memory."""
    return update_memory(
        memory_id=memory_id,
        title=title,
        content=content,
        memory_type=memory_type,
        occurred_at=occurred_at,
        importance=importance
    )


@mcp.tool()
def delete_memory_tool(memory_id: int):
    """Delete a memory and clean up unused tags."""
    return delete_memory(memory_id)


@mcp.tool()
def get_memory_tags_tool(memory_id: int):
    """Get tags associated with a memory."""
    return get_memory_tags(memory_id)


@mcp.tool()
def search_memories_by_tag_tool(tag_name: str):
    """Find memories by tag."""
    return search_memories_by_tag(tag_name)


@mcp.tool()
def link_memories_tool(
    source_memory_id: int,
    target_memory_id: int,
    relation: str = "related_to"
):
    """Manually link two memories."""
    return link_memories(
        source_memory_id,
        target_memory_id,
        relation
    )


@mcp.tool()
def get_memory_links_tool(memory_id: int):
    """Get links associated with a memory."""
    return get_memory_links(memory_id)


@mcp.tool()
def delete_memory_link_tool(link_id: int):
    """Delete a memory link."""
    return delete_memory_link(link_id)


@mcp.tool()
def list_all_memories_tool():
    """List all saved memories."""
    return list_all_memories()


@mcp.tool()
def list_all_tags_tool():
    """List all available tags."""
    return list_all_tags()


@mcp.tool()
def list_all_memory_links_tool():
    """List all memory links."""
    return list_all_memory_links()


if __name__ == "__main__":
    mcp.run(transport="http", host = "0.0.0.0", port = 8000)