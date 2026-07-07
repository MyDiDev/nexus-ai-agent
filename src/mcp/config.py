# src/mcp/config.py
import json
import os
from pathlib import Path
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters
from dotenv import load_dotenv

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
        print(f"MCP Server '{server_name}' registrado")
    
    return toolsets
