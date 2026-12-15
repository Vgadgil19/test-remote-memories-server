import asyncio
from fastmcp import Client
from pathlib import Path

SERVER_PATH = Path(__file__).resolve().parent.parent / "src" / "mcp_servers" / "main.py"

async def main():
    async with Client(SERVER_PATH) as client:
        print(await client.list_tools())
        print(await client.call_tool("roll_dice", {"n_dice" : 3}))
        print(await client.call_tool("calculator", {"a" : 99, "b" : 63.45, "operation" : "multiply"}))
        
asyncio.run(main())