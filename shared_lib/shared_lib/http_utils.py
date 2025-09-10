"""HTTP utilities for MCP servers."""

import httpx
from typing import Any, Dict, Optional
from datetime import datetime


async def make_request(
    url: str,
    headers: Optional[Dict[str, str]] = None,
    timeout: float = 30.0
) -> Dict[str, Any]:
    """Make HTTP request with standard error handling."""
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise handle_api_error(str(e))


def handle_api_error(error_msg: str) -> Exception:
    """Standardize API error responses across all MCP servers."""
    return Exception(f"API Error: {error_msg} at {datetime.now().isoformat()}")


def get_user_agent(server_name: str) -> str:
    """Standard user agent for all MCP servers."""
    return f"{server_name}-mcp/1.0"