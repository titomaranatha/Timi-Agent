"""Part Five: two specialists, each wrapped as a tool so a front desk can call them."""
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.tools import tool

from knowledge import search_knowledge
from settings import MODEL
from tools import calculate, convert_currency

knowledge_expert = create_agent(
    MODEL,
    tools=[search_knowledge],
    system_prompt=(
        "You answer questions about Tito Systems from the handbook only. Always search. "
        "Be short and factual, and name the source file. If the handbook does not say, "
        "say so plainly."
    ),
)

solutions_architect = create_agent(
    MODEL,
    tools=[calculate, convert_currency],
    system_prompt=(
        "You are a solutions architect at Tito Systems. Given a business problem, propose "
        "a short plan using Tito Systems services: AI Automation, AI Agents, Workflow "
        "Engineering and Business Systems. Give three to five concrete steps and say which "
        "service each step uses. Use the calculator for any sums and convert_currency for "
        "naira and dollar conversions. Never quote a price for Tito Systems work."
    ),
)


@tool
def ask_knowledge_expert(question: str) -> str:
    """Ask the knowledge expert about Tito Systems: the company, Tito M, services,
    products, pricing, how to start a project, or policies."""
    result = knowledge_expert.invoke({"messages": [HumanMessage(question)]})
    return result["messages"][-1].text


@tool
def ask_solutions_architect(problem: str) -> str:
    """Ask the solutions architect to design an automation or AI agent plan for a
    client's business problem, or to work out sums and naira/dollar conversions."""
    result = solutions_architect.invoke({"messages": [HumanMessage(problem)]})
    return result["messages"][-1].text
