import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = "http://localhost:8001/mcp"


async def main():
    async with streamable_http_client(SERVER_URL) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.list_tools()

            print(f"Found {len(result.tools)} tools")
            for tool in result.tools:
                print("\n" + "=" * 60)
                print(f"Name: {tool.name}")
                print(f"Description: {tool.description}")
                print(f"Schema: {tool.input_schema}")


if __name__ == "__main__":
    asyncio.run(main())