import re
import logging

logger = logging.getLogger("erc.security.validator")

class ValidationError(Exception):
    pass

def validate_input(disaster_type: str, population_count: int, resources: dict, location: str):
    """Validates the input parameters for the disaster scenario.
    
    Raises ValidationError if any check fails.
    """
    logger.info("Validating inputs...")
    
    if not disaster_type or not isinstance(disaster_type, str) or len(disaster_type.strip()) < 3:
        raise ValidationError("Invalid disaster type. Must be a string of at least 3 characters.")
        
    if not location or not isinstance(location, str) or len(location.strip()) < 2:
        raise ValidationError("Invalid location. Must be a string of at least 2 characters.")
        
    if population_count <= 0:
        raise ValidationError("Population count must be a positive integer.")
        
    if not isinstance(resources, dict):
        raise ValidationError("Resources must be a dictionary.")
        
    for k, v in resources.items():
        if not isinstance(v, int) or v < 0:
            raise ValidationError(f"Resource count for '{k}' must be a non-negative integer.")
            
    logger.info("Inputs validated successfully.")
    return True

def parse_input_text(text: str) -> dict:
    """Parses a text description into structured format for validation.
    
    Extracts:
    - Disaster type (e.g. flood, earthquake)
    - Location (e.g. Assam, Mumbai)
    - Population affected (e.g. 5000 people)
    - Available resources (e.g. 10 boats, 5 ambulances, 500 food kits)
    """
    # Lowercase for regex matching
    text_lower = text.lower()
    
    # Try to extract disaster type
    disaster_type = "Unknown"
    for d_type in ["flood", "earthquake", "cyclone", "hurricane", "landslide", "tsunami", "wildfire"]:
        if d_type in text_lower:
            disaster_type = d_type.capitalize()
            break
            
    # Try to extract population count
    pop_match = re.search(r'(\d+)\s*(?:people|residents|individuals|citizens|affected)', text_lower)
    population_count = int(pop_match.group(1)) if pop_match else 0
    
    # Try to extract location (Common format: "in Location", "affected Location")
    # Let's check common words or use a simple heuristic
    loc_match = re.search(r'in\s+([A-Za-z]+(?:\s+[A-Za-z]+)*)', text)
    location = loc_match.group(1).strip() if loc_match else "Unknown"
    
    # Try to extract resources
    resources = {}
    
    # Check for boats
    boats_match = re.search(r'(\d+)\s*(?:rescue\s+)?boats?', text_lower)
    if boats_match:
        resources["rescue_boats"] = int(boats_match.group(1))
        
    # Check for ambulances
    ambulances_match = re.search(r'(\d+)\s*ambulances?', text_lower)
    if ambulances_match:
        resources["ambulances"] = int(ambulances_match.group(1))
        
    # Check for food kits
    food_match = re.search(r'(\d+)\s*food\s*(?:kits|packs)?', text_lower)
    if food_match:
        resources["food_kits"] = int(food_match.group(1))
        
    return {
        "disaster_type": disaster_type,
        "population_count": population_count,
        "resources": resources,
        "location": location
    }
