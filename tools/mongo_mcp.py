"""Wire the OFFICIAL MongoDB MCP server into ADK as a toolset.

This is what satisfies the hackathon's "MongoDB as an MCP server" requirement: the
orchestrator gains live database tools (find, aggregate, list-collections, count,
insert, ...) served by the official `mongodb-mcp-server` over stdio — alongside our
custom Atlas Vector Search tools.

Enable with ENABLE_MONGODB_MCP=true in .env. Requires Node.js (`npx`) on PATH.
The function is defensive: if anything is missing it returns None so the rest of the
app (and your demo) keeps working with the custom tools.
"""
import config


def build_mongodb_mcp_toolset():
    """Return an ADK MCPToolset connected to mongodb-mcp-server, or None if disabled/unavailable."""
    if not config.ENABLE_MONGODB_MCP:
        return None

    try:
        from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
    except Exception as e:  # ADK not installed yet
        print(f"[mongo-mcp] MCPToolset unavailable: {e}")
        return None

    # The MongoDB MCP server launched over stdio via npx.
    # `--readOnly` is optional; we leave it off so the agent can also write the profile.
    server_args = ["-y", "mongodb-mcp-server", "--connectionString", config.MONGODB_URI]

    # ADK has shifted the connection-params class across versions. Try newest first.
    try:
        from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
        from mcp import StdioServerParameters

        conn = StdioConnectionParams(
            server_params=StdioServerParameters(command="npx", args=server_args),
        )
        return MCPToolset(connection_params=conn)
    except Exception:
        pass

    # Fallback: older ADK exposed StdioServerParameters directly from the toolset module.
    try:
        from google.adk.tools.mcp_tool.mcp_toolset import StdioServerParameters  # type: ignore

        conn = StdioServerParameters(command="npx", args=server_args)
        return MCPToolset(connection_params=conn)
    except Exception as e:
        print(f"[mongo-mcp] could not initialize (check `adk --version` / Node on PATH): {e}")
        return None
