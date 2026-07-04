import os
import sys
import logging
from google.adk import Agent
from google.adk.models.google_llm import Gemini

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from security.permissions import get_allowed_tools_for_agent

logger = logging.getLogger("erc.agents.responder_agent")

def create_responder_agent(model: Gemini, all_tools: list) -> Agent:
    """Creates and returns the consolidated Responder Agent."""
    logger.info("Initializing Responder Agent...")
    
    # Filter tools based on permissions
    allowed_tools = get_allowed_tools_for_agent("ResponderAgent", all_tools)
    
    instruction = """You are the Responder Agent, a consolidated sub-agent in the multi-agent emergency response coordinator system.
Your job is to generate the entire technical response plan covering Incident Analysis, Resource Allocation, Shelter Setup, Medical Support, Public Alerts, and Recovery.

CRITICAL: Look at the entire conversation history (especially the user's initial prompt, e.g. "A flood has affected 5000 people in Assam") to find the active disaster details, resources, and location. Do not say "N/A" or use placeholders.

You must:
1. Analyze the disaster type, estimate severity, priority, and list key risks. Use weather_tool and population_tool as needed.
2. Formulate resource allocation plans and check/allocate shelters. Use resource_tool and shelter_tool as needed.
3. Formulate medical response plans, team deployments, and identify disease risks.
4. Draft public emergency broadcasts, SMS alerts, and outline 7-day and 30-day recovery/infrastructure recommendations.

You MUST format your output as a raw JSON object (and nothing else, no markdown fences, just valid JSON) like this:
{
  "disaster_type": "<Disaster Type>",
  "severity": "<Severity Level>",
  "priority": "<Priority Level>",
  "risk_assessment": "<Key potential hazards and safety risks>",
  "resource_allocation_plan": "<Detailed allocation strategy>",
  "resources_allocated": {
    "boats": <count>,
    "ambulances": <count>,
    "food_kits": <count>
  },
  "additional_resources_recommended": {
    "boats_needed": <additional count>,
    "ambulances_needed": <additional count>,
    "food_kits_needed": <additional count>
  },
  "shelter_plan": "<Evacuation and sheltering strategy description>",
  "shelter_allocations": [
    {
      "shelter_name": "<Name of shelter>",
      "allocated_population": <count>,
      "remaining_capacity": <count>
    }
  ],
  "medical_response_plan": "<Detailed medical strategy>",
  "disease_risks_identified": ["Risk 1", "Risk 2"],
  "medical_team_deployments": [
    {
      "team_name": "<Team identifier>",
      "location": "<Target camp/area>"
    }
  ],
  "emergency_broadcast_alert": "<Broadcast message text>",
  "sms_alerts": ["<SMS text 1>", "<SMS text 2>"],
  "recovery_7_day_plan": "<7-day plan details>",
  "recovery_30_day_plan": "<30-day plan details>",
  "infrastructure_restoration_recommendations": ["<Recommendation 1>"]
}
Ensure the JSON is completely valid, parseable, and complete.
"""

    return Agent(
        name="ResponderAgent",
        description="Consolidated responder sub-agent that coordinates incident analysis, resources, shelters, medical, alerts, and recovery plans.",
        model=model,
        instruction=instruction,
        tools=allowed_tools
    )
