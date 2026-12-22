from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

import httpx
import json

mcp = MCPServer("mcp-weather")

WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    97: "Heavy thunderstorm",
    99: "Thunderstorm with heavy hail",
}


async def _search(place: str) -> dict:
    name = place.strip()
    if not name:
        raise ToolError("place is required")

    try:
        async with httpx.AsyncClient(timeout=10) as c:
            response = await c.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": name, "count": 1},
            )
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
        "country": place.get("country"),
    }


@mcp.tool()
async def geocode_search(name: str) -> dict:
    return await _search(name)


@mcp.tool()
async def get_weather(city: str) -> dict:
    place = await _search(city)
    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": "temperature_2m,weather_code,wind_speed_10m",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
    }
    try:
        async with httpx.AsyncClient(timeout=10) as c:
            response = await c.get(
                "https://api.open-meteo.com/v1/forecast", params=params
            )
            response.raise_for_status()
            current = response.json()["current"]
            return {
                "temp_c": current["temperature_2m"],
                "wind_kmh": current["wind_speed_10m"],
                "condition": WMO_CODES.get(current["weather_code"], "Unknown"),
                "time": current["time"],
            }
    except (httpx.HTTPError, ValueError):
        raise ToolError("weather lookup failed")


if __name__ == "__main__":
    mcp.run()
