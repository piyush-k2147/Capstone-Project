import os
import sys
import json
import logging

# Add both parent and current directory to sys.path to resolve imports cleanly
mcp_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(mcp_dir)
sys.path.insert(0, mcp_dir)
sys.path.insert(0, parent_dir)

from mcp.server.fastmcp import FastMCP

# Robust imports supporting both folder prefix and direct imports
try:
    from weather_tool import get_weather
    from shelter_tool import find_shelters
    from resource_tool import get_resources
    from population_tool import get_population_data
except ImportError:
    from mcp.weather_tool import get_weather
    from mcp.shelter_tool import find_shelters
    from mcp.resource_tool import get_resources
    from mcp.population_tool import get_population_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("erc.mcp.server")

# Initialize FastMCP
mcp = FastMCP("Emergency Response Coordinator Toolset")

@mcp.tool(name="weather_tool")
def mcp_get_weather(location: str) -> str:
    """Returns weather forecasts and warnings for a given location."""
    data = get_weather(location)
    return json.dumps(data, indent=2)

@mcp.tool(name="shelter_tool")
def mcp_find_shelters(location: str) -> str:
    """Returns available shelters and capacities for the specified location."""
    data = find_shelters(location)
    return json.dumps(data, indent=2)

@mcp.tool(name="resource_tool")
def mcp_get_resources(location: str) -> str:
    """Returns emergency resources available at the given location."""
    data = get_resources(location)
    return json.dumps(data, indent=2)

@mcp.tool(name="population_tool")
def mcp_get_population_data(location: str) -> str:
    """Returns population statistics for the specified location."""
    data = get_population_data(location)
    return json.dumps(data, indent=2)

if __name__ == "__main__":
    logger.info("Starting Emergency Response Coordinator MCP Server...")
    mcp.run()
