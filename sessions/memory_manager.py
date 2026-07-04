import uuid
import logging
from google.adk.sessions import InMemorySessionService

logger = logging.getLogger("erc.sessions.memory_manager")

class MemoryManager:
    def __init__(self):
        logger.info("Initializing Session Memory Manager...")
        self.session_service = InMemorySessionService()
        self.active_session_id = None
        
    async def get_or_create_session(self, session_id: str = None, app_name: str = "ERC_System", user_id: str = "user1") -> str:
        """Retrieves an existing session ID or creates a new one."""
        if session_id:
            # Check if session exists (or just register/track it)
            self.active_session_id = session_id
            logger.info(f"Using existing session ID: {session_id}")
        else:
            # Generate a new session
            self.active_session_id = str(uuid.uuid4())
            # Create session in ADK Session Service
            await self.session_service.create_session(
                session_id=self.active_session_id,
                app_name=app_name,
                user_id=user_id
            )
            logger.info(f"Created new session with ID: {self.active_session_id}")
            
        return self.active_session_id
        
    def append_message(self, role: str, content: str, session_id: str = None):
        """Appends a message event to the session history."""
        sid = session_id or self.active_session_id
        if not sid:
            sid = self.get_or_create_session()
            
        logger.info(f"Appending {role} message to session {sid}...")
        
        # In ADK, we can use append_event or update the session state/history.
        # Since InMemorySessionService has append_event, let's wrap it in a try-except
        # to ensure it is robust to variations in ADK versions, and fallback to custom state dictionary storage.
        try:
            # Create a mock/standard event
            event = {
                "role": role,
                "content": content
            }
            # Try calling append_event if exists
            if hasattr(self.session_service, "append_event"):
                self.session_service.append_event(session_id=sid, event=event)
            else:
                # Store in session state
                session = self.session_service.get_session(session_id=sid)
                if not hasattr(session, "state") or session.state is None:
                    session.state = {}
                if "history" not in session.state:
                    session.state["history"] = []
                session.state["history"].append(event)
        except Exception as e:
            logger.error(f"Error appending event to ADK Session Service: {e}. Falling back to internal dictionary.")
            # Standard fallback
            session = self.session_service.get_session(session_id=sid)
            if not hasattr(session, "state") or session.state is None:
                session.state = {}
            if "history" not in session.state:
                session.state["history"] = []
            session.state["history"].append({"role": role, "content": content})
            
    def get_session_history(self, session_id: str = None) -> list:
        """Retrieves all conversation history for the specified session."""
        sid = session_id or self.active_session_id
        if not sid:
            return []
            
        try:
            session = self.session_service.get_session(session_id=sid)
            if hasattr(session, "state") and session.state and "history" in session.state:
                return session.state["history"]
            
            # If stored using append_event, try to get events
            if hasattr(session, "events"):
                return [{"role": e.get("role"), "content": e.get("content")} for e in session.events if isinstance(e, dict)]
            elif hasattr(session, "history"):
                return session.history
                
            # Default to state check
            return []
        except Exception as e:
            logger.error(f"Error retrieving session history: {e}")
            return []
            
    def get_formatted_history(self, session_id: str = None) -> str:
        """Formats the session history into a readable transcript for the agent's context."""
        history = self.get_session_history(session_id)
        if not history:
            return ""
            
        formatted = []
        for msg in history:
            role_name = "User" if msg.get("role") == "user" else "Coordinator"
            formatted.append(f"{role_name}: {msg.get('content')}")
            
        return "\n\n".join(formatted)
