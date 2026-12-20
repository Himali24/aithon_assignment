import sys

from contextlib import asynccontextmanager

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

def create_server_parameters(
    dispute_id: str
) -> StdioServerParameters:
    """Configure a dispute-scoped MCP server subprocess."""

    return StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "dispute_agent.mcp.server"
        ],
        env={
            "DISPUTE_ID": dispute_id
        }
    )

@asynccontextmanager
async def create_mcp_session(dispute_id: str):
    """Create and manage a dispute-scoped MCP session."""

    server_params = create_server_parameters(dispute_id)

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            yield session


            