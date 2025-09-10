"""Weather MCP Server using FastMCP."""

from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP
from shared_lib import make_request, validate_coordinates, get_user_agent

# Initialize FastMCP server
mcp = FastMCP("weather")

# Constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = get_user_agent("weather")


async def get_gridpoint(latitude: float, longitude: float) -> dict[str, Any]:
    """Get NWS gridpoint data for coordinates."""
    url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    headers = {"User-Agent": USER_AGENT}
    return await make_request(url, headers)


async def get_forecast_data(forecast_url: str) -> dict[str, Any]:
    """Get forecast data from NWS forecast URL."""
    headers = {"User-Agent": USER_AGENT}
    return await make_request(forecast_url, headers)


def format_forecast(forecast_data: dict[str, Any]) -> str:
    """Format forecast data into readable text."""
    periods = forecast_data.get("properties", {}).get("periods", [])
    if not periods:
        return "No forecast data available."
    
    formatted_forecast = []
    for period in periods[:5]:  # Show next 5 periods
        name = period.get("name", "Unknown")
        temp = period.get("temperature", "Unknown")
        temp_unit = period.get("temperatureUnit", "")
        forecast = period.get("detailedForecast", "No details available")
        
        formatted_forecast.append(
            f"**{name}**: {temp}°{temp_unit}\n{forecast}\n"
        )
    
    return "\n".join(formatted_forecast)


@mcp.tool()
async def get_weather(latitude: float, longitude: float) -> str:
    """Get current weather forecast for given coordinates.
    
    Args:
        latitude: Latitude coordinate (-90 to 90)
        longitude: Longitude coordinate (-180 to 180)
        
    Returns:
        Formatted weather forecast string
    """
    # Validate coordinates
    if not validate_coordinates(latitude, longitude):
        return "Error: Invalid coordinates. Latitude must be -90 to 90, longitude must be -180 to 180."
    
    try:
        # Get gridpoint information
        gridpoint_data = await get_gridpoint(latitude, longitude)
        
        # Extract forecast URL
        properties = gridpoint_data.get("properties", {})
        forecast_url = properties.get("forecast")
        
        if not forecast_url:
            return "Error: Could not get forecast URL for these coordinates."
        
        # Get forecast data
        forecast_data = await get_forecast_data(forecast_url)
        
        # Format and return forecast
        return format_forecast(forecast_data)
        
    except Exception as e:
        return f"Error getting weather data: {str(e)}"


@mcp.tool()
async def get_weather_alerts(latitude: float, longitude: float) -> str:
    """Get weather alerts for given coordinates.
    
    Args:
        latitude: Latitude coordinate (-90 to 90)
        longitude: Longitude coordinate (-180 to 180)
        
    Returns:
        Weather alerts information
    """
    if not validate_coordinates(latitude, longitude):
        return "Error: Invalid coordinates."
    
    try:
        # Get alerts for the area
        url = f"{NWS_API_BASE}/alerts/active?point={latitude},{longitude}"
        headers = {"User-Agent": USER_AGENT}
        alerts_data = await make_request(url, headers)
        
        features = alerts_data.get("features", [])
        if not features:
            return "No active weather alerts for this location."
        
        formatted_alerts = []
        for alert in features[:3]:  # Show up to 3 alerts
            properties = alert.get("properties", {})
            event = properties.get("event", "Unknown Alert")
            headline = properties.get("headline", "No headline available")
            description = properties.get("description", "No description available")
            
            formatted_alerts.append(
                f"**{event}**\n{headline}\n\n{description[:200]}...\n"
            )
        
        return "\n".join(formatted_alerts)
        
    except Exception as e:
        return f"Error getting weather alerts: {str(e)}"


def main():
    """Run the weather MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()