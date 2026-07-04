import os
import sys
import asyncio
import logging
from dotenv import load_dotenv

# Load local environment variables (.env file) from current directory
dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(dotenv_path=dotenv_path)

# Add capstone project root to sys.path
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(parent_dir)

from security.prompt_guard import PromptInjectionError
from security.validator import ValidationError
from sessions.memory_manager import MemoryManager
from agents.coordinator_agent import OrchestrationEngine

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
# Lower third-party log noise
logging.getLogger("google").setLevel(logging.WARNING)
logging.getLogger("mcp").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)

logger = logging.getLogger("erc.main")

async def interactive_cli():
    print("=" * 60)
    print("Emergency Response Coordinator (ERC) Multi-Agent System")
    print("=" * 60)
    
    # Check for Gemini API key
    if not os.environ.get("GEMINI_API_KEY"):
        print("\nWARNING: GEMINI_API_KEY is not set in environment variables.")
        print("Please enter your Gemini API Key to run LLM agents (or press Enter to try using defaults):")
        key = input("> ").strip()
        if key:
            os.environ["GEMINI_API_KEY"] = key
        else:
            print("No key entered. LLM calls will fail if credentials are not configured in your environment.")
            
    # Initialize Memory Manager and Orchestration Engine
    memory_manager = MemoryManager()
    
    # We pass the memory manager's session service directly to the engine
    engine = OrchestrationEngine(
        model_name="gemini-2.5-flash",
        session_service=memory_manager.session_service
    )
    
    # Load the MCP server tools
    server_path = os.path.join(parent_dir, "mcp", "server.py")
    try:
        await engine.initialize_tools(server_path)
    except Exception as e:
        logger.error(f"Failed to initialize MCP Tools: {e}")
        print("\nError initializing MCP tools. Make sure 'mcp' server dependencies are installed.")
        return
        
    # Get/create session ID
    session_id = await memory_manager.get_or_create_session()
    print(f"\nActive Session ID: {session_id}")
    print("System ready. Enter 'exit' or 'quit' to terminate.\n")
    
    while True:
        try:
            print("-" * 60)
            print("Enter your disaster scenario or updates (e.g. 'Flood in Assam affecting 5000 people...'):")
            prompt = input("> ").strip()
            
            if not prompt:
                continue
                
            if prompt.lower() in ["exit", "quit"]:
                print("Shutting down engine...")
                break
                
            print("\nProcessing request, please wait...")
            
            # Fetch history context to pass to the engine
            history_context = memory_manager.get_formatted_history(session_id)
            
            # Run the multi-agent workflow
            final_plan = await engine.execute_workflow(
                user_prompt=prompt,
                session_id=session_id,
                history_context=history_context
            )
            
            # Print output plan
            print("\n" + "=" * 65)
            print("Compiled Emergency Response Plan")
            print("=" * 65)
            print(final_plan)
            print("=" * 65 + "\n")
            
            # Record successfully completed turn in session memory
            memory_manager.append_message("user", prompt, session_id)
            memory_manager.append_message("model", final_plan, session_id)
            
        except PromptInjectionError as pie:
            print(f"\n[SECURITY ALERT] {pie}\n")
        except ValidationError as ve:
            print(f"\n[INPUT ERROR] {ve}\n")
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}", exc_info=True)
            print(f"\n[SYSTEM ERROR] {e}\n")
            
    await engine.shutdown()
    print("ERC Session closed. Goodbye!")

if __name__ == "__main__":
    try:
        asyncio.run(interactive_cli())
    except KeyboardInterrupt:
        print("\nCLI terminated by user.")
