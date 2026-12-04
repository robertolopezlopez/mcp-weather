from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
import httpx

mcp = MCPServer("mcp-weather")

@mcp.tool()
async def geocode_search(name: str) -> dict:
    name = name.strip()
    if not name:
        raise ToolError("name is required")

    try:
        async with httpx.AsyncClient(timeout=10) as c:
            response = await c.get("https://geocoding-api.open-meteo.com/v1/search", params={"name": name, "count": 1})
            response.raise_for_status()
            results = response.json().get("results") or []
    except (httpx.HTTPError, ValueError):
        raise ToolError("geocoding failed")
    if not results:
        raise ToolError("not found")
    place = results[0]
    return {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "name": place.get("name"),
        "country": place.get("country")
    }

if __name__ == "__main__":
    mcp.run()
