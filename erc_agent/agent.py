import os
import sys
import asyncio
from dotenv import load_dotenv

# Load local environment variables from this directory
dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(dotenv_path=dotenv_path)

# Add project root folder to path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.models.google_llm import Gemini
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, StdioConnectionParams, StdioServerParameters
from google.genai import types

from agents.responder_agent import create_responder_agent
from agents.coordinator_agent import create_coordinator_agent

# Initialize tools synchronously for the ADK loader
server_path = os.path.join(parent_dir, "mcp", "server.py")
mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="python",
            args=[os.path.abspath(server_path)]
        )
    )
)

# Fetch tools from MCP server using an event loop
try:
    loop = asyncio.get_event_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

if loop.is_running():
    import threading
    all_tools = []
    def run_in_thread():
        global all_tools
        new_loop = asyncio.new_event_loop()
        all_tools = new_loop.run_until_complete(mcp_toolset.get_tools())
    t = threading.Thread(target=run_in_thread)
    t.start()
    t.join()
else:
    all_tools = loop.run_until_complete(mcp_toolset.get_tools())

# Define the models
model = Gemini(model="gemini-2.5-flash")

# Define the sub-agent
responder_agent = create_responder_agent(model, all_tools)

# Define asynchronous runner to execute sub-agents inside async tools
async def run_agent_async(agent, prompt: str) -> str:
    # Stagger calls to avoid burst rate limits (429 Resource Exhausted) on Gemini free tier
    await asyncio.sleep(2.0)
    
    temp_service = InMemorySessionService()
    runner = Runner(agent=agent, session_service=temp_service, app_name="SubAgentRunner")
    
    await temp_service.create_session(session_id="temp", app_name="SubAgentRunner", user_id="user1")
    
    msg = types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
    response_text = ""
    
    # Run using the asynchronous runner generator
    async for event in runner.run_async(user_id="user1", session_id="temp", new_message=msg):
        if getattr(event, "output", None):
            response_text += str(event.output)
        elif getattr(event, "content", None):
            response_text += str(event.content)
            
    if not response_text.strip():
        session = temp_service.get_session(session_id="temp")
        if hasattr(session, "history") and session.history:
            for h in reversed(session.history):
                if getattr(h, "role", "") == "model":
                    response_text = getattr(h, "content", "")
                    break
                    
    return response_text

# Define Coordinator Agent tools wrapping the sub-agents asynchronously
async def get_responder_plan(disaster_description: str) -> str:
    """Analyzes the disaster scenario and conducts incident analysis, resource planning, shelter allocations, medical plans, and recovery recommendations."""
    return await run_agent_async(responder_agent, disaster_description)

# The CoordinatorAgent is the root agent and has tools
root_agent = create_coordinator_agent(model, all_tools)

# Register the sub-agent tools to the Coordinator Agent
sub_agent_tools = [
    get_responder_plan
]
root_agent.tools = list(root_agent.tools) + sub_agent_tools

# Configure RetryConfig to automatically handle 429 Quota Exhausted limits
from google.adk.workflow._retry_config import RetryConfig
app_retry_config = RetryConfig(
    max_attempts=6,
    initial_delay=5.0,
    max_delay=60.0,
    backoff_factor=1.5
)
for agent in [responder_agent, root_agent]:
    agent.retry_config = app_retry_config
