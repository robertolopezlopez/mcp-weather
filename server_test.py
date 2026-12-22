import asyncio
import json
from unittest.mock import patch

import httpx
from mcp import ClientSession
from mcp.client._memory import InMemoryTransport

import server

GEOCODE = {
    "Kraków, Poland": {
        "latitude": 50.06143,
        "longitude": 19.93658,
        "name": "Krakow",
        "country": "Poland",
    },
    "León, Spain": {
        "latitude": 42.60003,
        "longitude": -5.57032,
        "name": "León",
        "country": "Spain",
    },
}


def mock_http():
    def handler(request):
        if request.url.host == "geocoding-api.open-meteo.com":
            name = request.url.params["name"]
            results = [GEOCODE[name]] if name in GEOCODE else []
            return httpx.Response(200, json={"results": results}, request=request)
        return httpx.Response(
            200,
            json={
                "current": {
                    "temperature_2m": 5.4,
                    "wind_speed_10m": 4.3,
                    "weather_code": 3,
                    "time": "2026-12-22T20:00",
                }
            },
            request=request,
        )

    transport = httpx.MockTransport(handler)
    client = httpx.AsyncClient

    def factory(*args, **kwargs):
        kwargs["transport"] = transport
        return client(*args, **kwargs)

    return patch.object(server.httpx, "AsyncClient", factory)


async def check_tools():
    async with (
        InMemoryTransport(server.mcp) as (read, write),
        ClientSession(read, write) as s,
    ):
        await s.initialize()
        tools = await s.list_tools()
        assert {t.name for t in tools.tools} == {"geocode_search", "get_weather"}
        for name in ("Kraków, Poland", "León, Spain", " ", "zzzzzzzzz"):
            r = await s.call_tool("geocode_search", {"name": name})
            weather = await s.call_tool("get_weather", {"city": name})
            if name.strip() and name != "zzzzzzzzz":
                assert not r.is_error, r.content
                geo = json.loads(r.content[0].text)
                assert geo == GEOCODE[name]
                assert not weather.is_error, weather.content
                current = json.loads(weather.content[0].text)
                assert current == {
                    "temp_c": 5.4,
                    "wind_kmh": 4.3,
                    "condition": "Overcast",
                    "time": "2026-12-22T20:00",
                }
            else:
                assert r.is_error, r.content
                assert weather.is_error, weather.content
                expected = "place is required" if not name.strip() else "not found"
                assert expected in r.content[0].text
                assert expected in weather.content[0].text


def test_mcp_tools():
    with mock_http():
        asyncio.run(check_tools())


if __name__ == "__main__":
    test_mcp_tools()
