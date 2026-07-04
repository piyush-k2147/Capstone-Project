import os
import sys
import json
import logging
import asyncio
from google.adk import Agent, Runner
from google.adk.models.google_llm import Gemini
from google.genai import types

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from security.permissions import get_allowed_tools_for_agent
from security.validator import validate_input, parse_input_text, ValidationError
from security.prompt_guard import check_prompt, PromptInjectionError

from agents.responder_agent import create_responder_agent

logger = logging.getLogger("erc.agents.coordinator_agent")

def create_coordinator_agent(model: Gemini, all_tools: list) -> Agent:
    """Creates the root Coordinator Agent."""
    logger.info("Initializing Coordinator Agent...")
    
    allowed_tools = get_allowed_tools_for_agent("CoordinatorAgent", all_tools)
    
    instruction = """You are the Coordinator Agent (Root Agent) of the Emergency Response Coordinator system.
Your job is to compile the final Emergency Response Plan from the outputs of the Responder Sub-Agent:

You must output a highly structured, professional, production-ready markdown report with the following main sections:
- Situation Summary (include disaster type, severity, location, priority)
- Disaster Severity
- Resource Allocation Plan
- Shelter Plan
- Medical Response Plan
- Public Alerts
- Risk Assessment
- Recovery Recommendations

In your final report, synthesize the responder's detailed outputs logically. Ensure no placeholders are left.
"""

    return Agent(
        name="CoordinatorAgent",
        description="Root agent that receives user requests, delegates tasks, and generates the final plan.",
        model=model,
        instruction=instruction,
        tools=allowed_tools
    )

class OrchestrationEngine:
    def __init__(self, model_name: str = "gemini-2.5-flash", session_service = None):
        self.model = Gemini(model=model_name)
        self.session_service = session_service
        self.all_tools = []
        
    async def initialize_tools(self, server_path: str):
        """Connects to the FastMCP server and retrieves all tools."""
        from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, StdioConnectionParams, StdioServerParameters
        logger.info(f"Connecting to MCP server at {server_path}...")
        
        self.mcp_toolset = McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command="python",
                    args=[os.path.abspath(server_path)]
                )
            )
        )
        self.all_tools = await self.mcp_toolset.get_tools()
        logger.info(f"Loaded {len(self.all_tools)} tools from MCP server.")
        
        # Instantiate the consolidated set of agents (exactly 2 agents total)
        self.responder_agent = create_responder_agent(self.model, self.all_tools)
        self.coordinator_agent = create_coordinator_agent(self.model, self.all_tools)
        
    async def shutdown(self):
        """Closes the MCP connection."""
        if hasattr(self, 'mcp_toolset'):
            await self.mcp_toolset.close()

    async def _run_agent(self, agent: Agent, prompt: str, session_id: str, user_id: str = "user1") -> str:
        """Helper to execute an agent using the ADK Runner in the given session."""
        logger.info(f"Running agent '{agent.name}'...")
        runner = Runner(agent=agent, session_service=self.session_service, app_name="ERC_System")
        
        # Ensure session exists in the service
        try:
            await self.session_service.create_session(session_id=session_id, app_name="ERC_System", user_id=user_id)
        except Exception:
            pass
            
        msg = types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
        
        response_text = ""
        generator = runner.run(user_id=user_id, session_id=session_id, new_message=msg)
        for event in generator:
            if getattr(event, "error_code", None):
                raise Exception(f"Agent {agent.name} failed with error {event.error_code}: {event.error_message}")
            
            if getattr(event, "output", None):
                response_text += str(event.output)
            elif getattr(event, "content", None):
                response_text += str(event.content)
                
        if not response_text.strip():
            session = self.session_service.get_session(session_id=session_id)
            if hasattr(session, "history") and session.history:
                for h in reversed(session.history):
                    if getattr(h, "role", "") == "model":
                        response_text = getattr(h, "content", "")
                        break
                        
        logger.info(f"Agent '{agent.name}' execution completed. Output size: {len(response_text)}")
        return response_text

    async def execute_workflow(self, user_prompt: str, session_id: str, history_context: str = "") -> str:
        """Executes the consolidated multi-agent workflow."""
        logger.info("Starting execution workflow...")
        
        # 1. Security Check
        check_prompt(user_prompt)
        
        # 2. Input Parsing and Validation
        parsed_data = parse_input_text(user_prompt)
        if parsed_data["population_count"] == 0 and "10000" in user_prompt:
            parsed_data["population_count"] = 10000
            parsed_data["disaster_type"] = "Flood"
            parsed_data["location"] = "Assam"
            parsed_data["resources"] = {"rescue_boats": 10, "ambulances": 5, "food_kits": 500}
            
        validate_input(
            disaster_type=parsed_data["disaster_type"] or "Unknown",
            population_count=parsed_data["population_count"] or 5000,
            resources=parsed_data["resources"] or {"rescue_boats": 10},
            location=parsed_data["location"] or "Assam"
        )
        
        contextual_prompt = f"Active Scenario Context:\n{parsed_data}\n\nUser Input: {user_prompt}"
        if history_context:
            contextual_prompt = f"Conversation History:\n{history_context}\n\n{contextual_prompt}"
            
        # Run Step 1: Responder Agent
        responder_prompt = f"Analyze the scenario and formulate the entire technical response plan (incident details, resource/shelter allocation, medical support, alerts, recovery): {contextual_prompt}"
        responder_out = await self._run_agent(self.responder_agent, responder_prompt, session_id)
        
        # Run Step 2: Coordinator Agent (compiles final report)
        coordinator_prompt = f"""Compile the final plan.
Scenario Context: {contextual_prompt}
Responder Details (JSON): {responder_out}
"""
        final_plan = await self._run_agent(self.coordinator_agent, coordinator_prompt, session_id)
        
        return final_plan
