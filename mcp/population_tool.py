import logging

logger = logging.getLogger("erc.mcp.population")

def get_population_data(location: str) -> dict:
    """Returns population statistics for the specified location."""
    logger.info(f"Looking up population for: {location}")
    loc_lower = location.lower()
    
    if "assam" in loc_lower or "guwahati" in loc_lower:
        return {
            "location": location,
            "total_population": 31200000,
            "density_sq_km": 398,
            "vulnerable_groups": {
                "children_under_5": "9.5%",
                "elderly_over_60": "8.2%",
                "low_lying_area_residents": "22.4%"
            }
        }
    elif "mumbai" in loc_lower or "maharashtra" in loc_lower:
        return {
            "location": location,
            "total_population": 20400000,
            "density_sq_km": 21000,
            "vulnerable_groups": {
                "children_under_5": "8.1%",
                "elderly_over_60": "9.5%",
                "low_lying_area_residents": "35.0%"
            }
        }
    else:
        return {
            "location": location,
            "total_population": 150000,
            "density_sq_km": 500,
            "vulnerable_groups": {
                "children_under_5": "7.0%",
                "elderly_over_60": "10.0%",
                "low_lying_area_residents": "10.0%"
            }
        }
