from pathlib import Path
from google.adk.agents.llm_agent import Agent
from google.adk.tools.agent_tool import AgentTool
from utils import load_instruction

# Import the description agent from its current location
from description.agent import root_agent as description_agent

INSTRUCTION_PATH = Path(__file__).resolve().parent / "instruction.md"

instruction = load_instruction(INSTRUCTION_PATH)

# Wrap description agent as a tool
description_tool = AgentTool(agent=description_agent)

root_agent = Agent(
    model='gemini-2.5-flash',
    name='lego_issuer',
    description='Orchestrator agent for preparing LEGO auction offers for Allegro in Polish. Coordinates the process of creating complete listings including descriptions, pricing, titles, and categorization.',
    instruction=instruction,
    tools=[description_tool],  # Add description agent as a tool
)
