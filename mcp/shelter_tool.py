import logging

logger = logging.getLogger("erc.mcp.shelter")

def find_shelters(location: str) -> dict:
    """Returns available shelters and capacities for the specified location."""
    logger.info(f"Looking up shelters for: {location}")
    loc_lower = location.lower()
    
    if "assam" in loc_lower or "guwahati" in loc_lower:
        return {
            "location": location,
            "shelters": [
                {"name": "Assam Relief Camp Alpha", "capacity": 2000, "occupied": 1200, "status": "Active"},
                {"name": "Guwahati Community Center", "capacity": 1500, "occupied": 400, "status": "Active"},
                {"name": "Dispur Stadium Shelter", "capacity": 3000, "occupied": 0, "status": "Ready"}
            ]
        }
    elif "mumbai" in loc_lower or "maharashtra" in loc_lower:
        return {
            "location": location,
            "shelters": [
                {"name": "Dharavi Sports Complex", "capacity": 5000, "occupied": 1500, "status": "Active"},
                {"name": "Andheri West Shelter", "capacity": 2000, "occupied": 1800, "status": "Full"}
            ]
        }
    else:
        return {
            "location": location,
            "shelters": [
                {"name": "Central District Shelter", "capacity": 1000, "occupied": 100, "status": "Active"},
                {"name": "Regional Gymnasium", "capacity": 800, "occupied": 0, "status": "Ready"}
            ]
        }
