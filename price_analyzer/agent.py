from pathlib import Path
from google.adk.agents.llm_agent import Agent
from google.adk.tools import GoogleSearchTool
from utils import load_instruction

INSTRUCTION_PATH = Path(__file__).resolve().parent / "instruction.md"

instruction = load_instruction(INSTRUCTION_PATH)

# Create Google Search tool for price research
google_search = GoogleSearchTool()

root_agent = Agent(
    model='gemini-2.5-flash',
    name='price_analyzer_agent',
    description='Agent responsible for analyzing LEGO set prices in the Polish market. Uses Google Search to find prices on promoklocki.pl and provides competitive pricing recommendations for Allegro listings based on market data, set characteristics, and availability.',
    instruction=instruction,
    tools=[
        google_search,  # Google Search for finding prices on promoklocki.pl
    ]
)
