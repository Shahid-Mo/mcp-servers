# MCP Servers Collection

A mono-repository containing multiple MCP (Model Context Protocol) servers for use with Claude Desktop and Claude Code.

## 🚀 Quick Start

```bash
# Clone and setup
git clone <your-repo-url>
cd mcp-servers
uv sync

# Run a specific server
cd weather
uv run weather

# Or run from root
uv run --directory weather weather
```

## 📦 Available Servers

### Weather Server
- **Package**: `weather-mcp`
- **Command**: `weather`
- **Description**: Get weather forecasts and alerts using National Weather Service API
- **Tools**:
  - `get_weather(latitude, longitude)` - Current weather forecast
  - `get_weather_alerts(latitude, longitude)` - Active weather alerts

### SEO Tooling Server  
- **Package**: `seo-mcp`
- **Command**: `seo`
- **Description**: Analyze websites for SEO optimization
- **Tools**:
  - `analyze_page_seo(url)` - Complete SEO analysis
  - `extract_keywords(url, max_keywords)` - Extract top keywords

## 🔧 Configuration

### For Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "weather": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/mcp-servers/weather", "weather"],
      "env": {}
    },
    "seo": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/mcp-servers/seo_tooling", "seo"],
      "env": {}
    }
  }
}
```

### For Claude Code

Same configuration works! Claude Code can use the same MCP servers.

## 🏗️ Development

### Adding a New Server

1. Create new directory: `mkdir my_new_server`
2. Add to workspace in root `pyproject.toml`:
   ```toml
   [tool.uv.workspace]
   members = ["shared_lib", "weather", "seo_tooling", "my_new_server"]
   ```
3. Create `my_new_server/pyproject.toml`:
   ```toml
   [project]
   name = "my-new-server-mcp"
   dependencies = ["mcp[cli]", "shared-lib"]
   
   [project.scripts]
   my-server = "my_new_server.server:main"
   ```
4. Implement using FastMCP pattern

### Code Quality

```bash
# Lint all packages
uv run ruff check .

# Format code
uv run ruff format .

# Type checking
uv run mypy .
```

## 📁 Project Structure

```
mcp-servers/
├── pyproject.toml           # Workspace root
├── shared_lib/              # Common utilities
│   ├── pyproject.toml
│   └── shared_lib/
│       ├── __init__.py
│       ├── http_utils.py
│       └── validation.py
├── weather/                 # Weather MCP server
│   ├── pyproject.toml
│   └── weather/
│       ├── __init__.py
│       └── server.py
├── seo_tooling/            # SEO MCP server
│   ├── pyproject.toml
│   └── seo_tooling/
│       ├── __init__.py
│       └── server.py
└── .github/
    └── workflows/
        └── ci.yml
```

## 🔍 Why This Structure?

**Mono-repo Benefits**:
- ✅ Shared development tools and standards
- ✅ Easy to add new servers
- ✅ Reuse common utilities via `shared_lib`
- ✅ Single place for all your MCP experiments

**Individual Packages**:
- ✅ Each server can be used independently
- ✅ Clear dependencies and versions
- ✅ Easy to extract to separate repo later if needed

## 🤝 Contributing

1. Add your server following the existing patterns
2. Use `shared_lib` for common functionality
3. Include example configuration
4. Test with both Claude Desktop and Claude Code