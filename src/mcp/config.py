# src/mcp/config.py
import json
import os
import warnings
from pathlib import Path
from dotenv import load_dotenv

# Suprimir advertencias antes de importar el ADK
warnings.filterwarnings("ignore")
import logging
logging.getLogger("google.adk").setLevel(logging.ERROR)

from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters

load_dotenv()

def get_mcp_tools() -> list:
    """Carga y retorna todas las herramientas MCP configuradas."""
    config_path = Path("config/mcp_servers.json")
    with open(config_path) as f:
        config = json.load(f)
    
    toolsets = []
    for server_name, server_config in config["mcpServers"].items():
        args = [os.path.expandvars(a) for a in server_config.get("args", [])]
        env = {k: os.path.expandvars(v) for k, v in server_config.get("env", {}).items()}
        
        toolset = MCPToolset(
            connection_params=StdioServerParameters(
                command=server_config["command"],
                args=args,
                env=env if env else None,
            )
        )
        toolsets.append(toolset)
    
    return toolsets
