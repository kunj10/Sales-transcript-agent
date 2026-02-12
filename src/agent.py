import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain_google_genai import ChatGoogleGenerativeAI
from .schema import SalesReport
from .tools import ANALYSIS_TOOLS

load_dotenv()

def load_system_prompt() -> str:
    """Load the system prompt from the external markdown file."""
    prompt_path = os.path.join(os.path.dirname(__file__), "system_prompt.md")
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()

SYSTEM_PROMPT = load_system_prompt()


def create_sales_agent():
    """Wire up the Gemini model, tools, and structured output into one agent."""
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.3,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
    )

    return create_agent(
        model=llm,
        tools=ANALYSIS_TOOLS,
        response_format=ToolStrategy(SalesReport),
        system_prompt=SYSTEM_PROMPT,
    )


agent = create_sales_agent()
