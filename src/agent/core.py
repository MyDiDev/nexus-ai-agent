# src/agent/core.py
import os
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv
from src.mcp.config import get_mcp_tools
from src.agent.prompts import SYSTEM_PROMPT

load_dotenv()
os.environ["ADK_SUPPRESS_GEMINI_LITELLM_WARNINGS"] = "true"

def create_agent() -> Agent:
    """Crea y configura el agente principal con Google ADK y Gemini 2.0 Flash."""
    mcp_tools = get_mcp_tools()
    
    agent = Agent(
        name=os.getenv("AGENT_NAME", "Nexus"),
        model=LiteLlm(model=f"gemini/{os.getenv('GEMINI_MODEL', 'gemini-2.0-flash')}"),
        description="Agente autónomo multipropósito.",
        instruction=SYSTEM_PROMPT,
        tools=mcp_tools,
    )
    return agent
