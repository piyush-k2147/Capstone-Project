import logging

logger = logging.getLogger("erc.mcp.weather")

def get_weather(location: str) -> dict:
    """Returns weather forecasts and warnings for a given location."""
    logger.info(f"Fetching weather for: {location}")
    loc_lower = location.lower()
    
    # Static data for simulation/realism
    if "assam" in loc_lower or "guwahati" in loc_lower:
        return {
            "location": location,
            "forecast": "Heavy to very heavy rainfall expected over the next 48 hours.",
            "temperature": "28°C",
            "humidity": "95%",
            "warnings": ["Red Alert: Severe flood warning, flash flood risks high.", "Landslide threat in hilly terrains."]
        }
    elif "mumbai" in loc_lower or "maharashtra" in loc_lower:
        return {
            "location": location,
            "forecast": "Moderate rain with occasional thunderstorms.",
            "temperature": "30°C",
            "humidity": "88%",
            "warnings": ["Yellow Alert: High tide warning, avoid coastal areas."]
        }
    elif "florida" in loc_lower or "miami" in loc_lower:
        return {
            "location": location,
            "forecast": "Category 3 Hurricane warning, high winds and storm surges.",
            "temperature": "26°C",
            "humidity": "90%",
            "warnings": ["Hurricane Warning: Mandatory evacuation in low-lying zones."]
        }
    else:
        # Generic response for other locations
        return {
            "location": location,
            "forecast": "Unsettled weather with scattered showers and overcast skies.",
            "temperature": "24°C",
            "humidity": "82%",
            "warnings": ["General Alert: Rainy conditions may cause waterlogging in low-lying areas."]
        }
