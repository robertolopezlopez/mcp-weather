# mcp-weather

[![CI](https://github.com/robertolopezlopez/mcp-weather/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/robertolopezlopez/mcp-weather/actions/workflows/ci.yml)

Open-Meteo weather MCP server.

Tools:

- `geocode_search(name)` — city name to coordinates.
- `get_weather(city)` — current temperature, wind, condition, time.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install "mcp>=2.3"
```

Run manually over stdio:

```bash
.venv/bin/python server.py
```

Every client below needs the **absolute** path to the venv interpreter and to `server.py`. Restart the client after editing its config.

## Registering the MCP

### 1. Cursor

Project config `.cursor/mcp.json`, or global `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "weather": {
      "command": "/absolute/path/to/mcp-weather/.venv/bin/python",
      "args": ["/absolute/path/to/mcp-weather/server.py"]
    }
  }
}
```

### 2. Claude Code / Claude Desktop

Claude Code:

```bash
claude mcp add weather -- /absolute/path/to/mcp-weather/.venv/bin/python /absolute/path/to/mcp-weather/server.py
```

Or project `.mcp.json`:

```json
{
  "mcpServers": {
    "weather": {
      "type": "stdio",
      "command": "/absolute/path/to/mcp-weather/.venv/bin/python",
      "args": ["/absolute/path/to/mcp-weather/server.py"]
    }
  }
}
```

Claude Desktop uses the same `mcpServers` object in `claude_desktop_config.json`:

- Linux: `~/.config/Claude/claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

### 3. Codex

`~/.codex/config.toml`:

```toml
[mcp_servers.weather]
command = "/absolute/path/to/mcp-weather/.venv/bin/python"
args = ["/absolute/path/to/mcp-weather/server.py"]
```

Verify with `codex mcp list`.

### 4. OpenCode

`~/.config/opencode/opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "weather": {
      "type": "local",
      "command": [
        "/absolute/path/to/mcp-weather/.venv/bin/python",
        "/absolute/path/to/mcp-weather/server.py"
      ],
      "enabled": true
    }
  }
}
```
## Running tests

```sh
$ uv run pytest -qv
================================== test session starts ===================================
platform linux -- Python 3.14.10, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/roberto/workspace/mcp-weather
configfile: pyproject.toml
plugins: anyio-4.16.0, platformdirs-4.16.0
collected 1 item

server_test.py .                                                                   [100%]

=================================== 1 passed in 1.66s ====================================
$
```

## Notes

- Point at `.venv/bin/python`, not system `python3`.
- Use stdio; do not add flags or transports.
- Missing city or provider failure returns an MCP error result; the server stays up.
