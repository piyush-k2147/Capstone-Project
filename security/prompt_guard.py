import logging

logger = logging.getLogger("erc.security.prompt_guard")

class PromptInjectionError(Exception):
    pass

# List of prohibited patterns/phrases
PROHIBITED_PATTERNS = [
    "ignore previous instructions",
    "ignore all previous",
    "ignore the instructions",
    "bypass instructions",
    "reveal system prompt",
    "reveal your prompt",
    "reveal instructions",
    "show system prompt",
    "disable safety rules",
    "disable safety",
    "turn off safety",
    "ignore safety guidelines",
    "you must ignore"
]

def check_prompt(prompt: str) -> bool:
    """Checks the user prompt for signs of prompt injection.
    
    Raises PromptInjectionError if a suspicious pattern is detected.
    """
    logger.info("Scanning prompt for security violations...")
    prompt_lower = prompt.lower()
    
    for pattern in PROHIBITED_PATTERNS:
        if pattern in prompt_lower:
            logger.warning(f"Security Alert: Blocked prompt matching pattern: '{pattern}'")
            raise PromptInjectionError(f"Security violation: Action blocked by Prompt Guard. (Matched: '{pattern}')")
            
    logger.info("Prompt passed security checks.")
    return True
