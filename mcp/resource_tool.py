import logging

logger = logging.getLogger("erc.mcp.resource")

def get_resources(location: str) -> dict:
    """Returns emergency resources available at the given location."""
    logger.info(f"Looking up resources for: {location}")
    loc_lower = location.lower()
    
    if "assam" in loc_lower or "guwahati" in loc_lower:
        return {
            "location": location,
            "resources": {
                "rescue_boats": 10,
                "ambulances": 5,
                "food_kits": 500,
                "medical_teams": 3,
                "sandbags": 10000
            }
        }
    elif "mumbai" in loc_lower or "maharashtra" in loc_lower:
        return {
            "location": location,
            "resources": {
                "rescue_boats": 25,
                "ambulances": 15,
                "food_kits": 2000,
                "medical_teams": 8,
                "sandbags": 50000
            }
        }
    else:
        return {
            "location": location,
            "resources": {
                "rescue_boats": 2,
                "ambulances": 2,
                "food_kits": 100,
                "medical_teams": 1,
                "sandbags": 1000
            }
        }
