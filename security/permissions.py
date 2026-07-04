import logging

logger = logging.getLogger("erc.security.permissions")

# Mapping of agents to their permitted tools
AGENT_TOOL_PERMISSIONS = {
    "IncidentAgent": ["weather_tool", "population_tool"],
    "MedicalAgent": ["weather_tool", "resource_tool"],
    "CoordinatorAgent": ["weather_tool", "shelter_tool", "resource_tool", "population_tool"],
    "ResponderAgent": ["weather_tool", "population_tool", "resource_tool", "shelter_tool"],
    "ResourceAgent": ["resource_tool"],
    "ShelterAgent": ["shelter_tool"],
    "CommunicationAgent": [],
    "RecoveryAgent": []
}

def verify_tool_access(agent_name: str, tool_name: str) -> bool:
    """Verifies if a specific agent is allowed to access a specific tool.
    
    Returns True if allowed, False otherwise.
    """
    allowed_tools = AGENT_TOOL_PERMISSIONS.get(agent_name, [])
    is_allowed = tool_name in allowed_tools
    
    if is_allowed:
        logger.info(f"Access GRANTED: Agent '{agent_name}' accessed tool '{tool_name}'.")
    else:
        logger.warning(f"Access DENIED: Agent '{agent_name}' attempted to access tool '{tool_name}'.")
        
    return is_allowed

def get_allowed_tools_for_agent(agent_name: str, all_tools: list) -> list:
    """Filters the list of all tools to only return those permitted for the agent.
    
    This can be used when instantiating the Agent class with its tools list.
    """
    allowed_names = AGENT_TOOL_PERMISSIONS.get(agent_name, [])
    # Filter the tools by name
    filtered = []
    for t in all_tools:
        # Check if t is an MCPToolset or function tool, and get its name
        name = getattr(t, "name", None) or getattr(t, "__name__", str(t))
        # Remove suffix or prefix if any
        if any(allowed in name for allowed in allowed_names):
            filtered.append(t)
            
    logger.info(f"Filtered tools for '{agent_name}': {[getattr(x, 'name', str(x)) for x in filtered]}")
    return filtered
