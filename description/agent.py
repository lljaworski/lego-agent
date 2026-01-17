from pathlib import Path
from google.adk.agents.llm_agent import Agent
from google.adk.tools import FunctionTool
from utils import load_instruction
from utils.lego_tools import (
    search_lego_set,
    get_set_minifigs,
    get_brickset_set_info,
    get_complete_set_info
)

INSTRUCTION_PATH = Path(__file__).resolve().parent / "instruction.md"

instruction = load_instruction(INSTRUCTION_PATH)

# Create function tools for LEGO API access
# Note: FunctionTool only accepts 'func' parameter
# Tool name comes from function.__name__
# Tool description comes from function.__doc__ (docstring)

complete_info_tool = FunctionTool(func=get_complete_set_info)

search_tool = FunctionTool(func=search_lego_set)

minifigs_tool = FunctionTool(func=get_set_minifigs)

brickset_tool = FunctionTool(func=get_brickset_set_info)

root_agent = Agent(
    model='gemini-2.5-flash',
    name='lego_description_agent',
    description='Agent responsible for finding LEGO sets by number and preparing auction content for Allegro. Uses Rebrickable and Brickset APIs to fetch accurate set data, then formats it for Allegro listings in Polish.',
    instruction=instruction,
    tools=[
        complete_info_tool,  # Primary tool - gets all data in one call
        search_tool,         # Backup - Rebrickable only
        minifigs_tool,       # Detailed minifigure data
        brickset_tool        # Backup - Brickset for additional details
    ]
)
