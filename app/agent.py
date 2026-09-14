# This is where LangGraph is supposed to live I guess
# This is where the tools will also be implemented. You will need to get them using a from tools.toolname import toolname
# I got this code from chatGPT because I couldnt find docs in langgraph for specifically using ollama in a python environment (lines 3-24)
from typing import TypedDict
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
# Tools for database manipulation
from tools.database_tools import (create_user_tool, delete_user_tool, update_user_tool, get_users_tool)

# List of the tools defined with @tool
tools = [
    create_user_tool,
    delete_user_tool,
    update_user_tool,
    delete_user_tool
]

llm = ChatOllama(
    model="llama3.2",
    temperature=0
)

llm_with_tools = llm.bind_tools(tools)

class AgentState(TypedDict):
    messages: list

def call_llm(state: AgentState):
    response = llm_with_tools.invoke(state["messages"])

    return {
        "messages": [response]
    }

graph = StateGraph(AgentState)

graph.add_node("llm", call_llm)
graph.add_node("tools", ToolNode(tools))

graph.add_edge(START, "llm")

# Determines if a tool call is needed. if not, it doesnt need to create this edge, otherwise, it gets the tool and uses it.
graph.add_conditional_edges(
    "llm",
    tools_condition
)

graph.add_edge("tools", "llm")

agent = graph.compile()