from pathlib import Path
import os
from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from utils import load_instruction

# Import sub-agents
from description.agent import root_agent as description_agent
from price_analyzer.agent import root_agent as price_analyzer_agent

INSTRUCTION_PATH = Path(__file__).resolve().parent / "instruction.md"

instruction = load_instruction(INSTRUCTION_PATH)

# Wrap sub-agents as tools
description_tool = AgentTool(agent=description_agent)
price_analyzer_tool = AgentTool(agent=price_analyzer_agent)

# Get the path to the Allegro MCP server
MCP_SERVER_PATH = os.getenv(
    'MCP_SERVER_PATH',
    str(Path.home() / 'PycharmProjects' / 'allegro_mcp' / 'server.py')
)

# Get the Python interpreter from allegro_mcp's virtual environment
# This ensures the server runs with its own dependencies (fastmcp, etc.)
ALLEGRO_PYTHON = os.getenv(
    'ALLEGRO_PYTHON',
    str(Path.home() / 'PycharmProjects' / 'allegro_mcp' / '.venv' / 'bin' / 'python')
)

# Create McpToolset for Allegro MCP Server
allegro_mcp_tools = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=ALLEGRO_PYTHON,  # Use allegro_mcp's Python interpreter
            args=[MCP_SERVER_PATH],
            env={
                'ALLEGRO_CLIENT_ID': os.getenv('ALLEGRO_CLIENT_ID', ''),
                'ALLEGRO_CLIENT_SECRET': os.getenv('ALLEGRO_CLIENT_SECRET', ''),
                'APP_ENV': os.getenv('APP_ENV', 'test'),
            }
        ),
    ),
    # Optional: you can filter tools if needed
    # tool_filter=['start_device_auth', 'confirm_device_auth', ...]
)

root_agent = Agent(
    model='gemini-2.5-flash',
    name='lego_issuer',
    description='Orchestrator agent for preparing LEGO auction offers for Allegro in Polish. Coordinates the process of creating complete listings including descriptions, pricing, titles, and categorization.',
    instruction=instruction,
    tools=[
        description_tool,
        price_analyzer_tool,  # Price analysis using Google Search on promoklocki.pl
        allegro_mcp_tools,  # All Allegro MCP tools
    ],
)
