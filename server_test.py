import asyncio
import asyncio
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def main():
    params = StdioServerParameters(command=".venv/bin/python", args=["server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as s:
            await s.initialize()
            tools = await s.list_tools()
            for name in ("Kraków", "León, Spain", " ", "zzzzzzzzz"):
                r = await s.call_tool("geocode_search", {"name": name})
                weather = await s.call_tool("get_weather", {"city": name})


asyncio.run(main())
