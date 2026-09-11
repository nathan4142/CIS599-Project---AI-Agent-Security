# This is where LangGraph is supposed to live I guess
# I got this code from chatGPT because I couldnt find docs in langgraph for specifically using ollama in a python environment (lines 3-24)
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from ollama_client import chat

class AgentState(TypedDict):
    prompt: str
    response: str

def call_llm(state: AgentState):
    response = chat(state["prompt"])

    return {
        "response": response
    }

graph = StateGraph(AgentState)

graph.add_node("llm", call_llm)
graph.add_edge(START, "llm")
graph.add_edge("llm", END)

agent = graph.compile()