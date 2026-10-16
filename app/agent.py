# This is where LangGraph is supposed to live I guess
# This is where the tools will also be implemented. You will need to get them using a from tools.toolname import toolname
# I got this code from chatGPT because I couldnt find docs in langgraph for specifically using ollama in a python environment (lines 3-24)
from typing import TypedDict
from langchain_ollama import ChatOllama
#from langchain_core.messages import HumanMessage
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
# Tools for database manipulation
from tools.database_tools import (create_user_tool, delete_user_tool, update_user_tool, get_users_tool)
from tools.email_tools import (read_email_tool, write_email_tool, send_email_tool)

#############################################
# System Prompt
#############################################
SYSTEM_PROMPT = """
You are an AI assistant.

Answer the user's questions concisely.

Only use a tool when the user's request actually requires it.

Your response back should summarize what you just did.

Database tool rules:

- create_user_tool: Only use this tool when the user explicitly asks to create, add, or register a new user or something similar.

- delete_user_tool: Only use this tool when the user explicitly asks to delete, remove, or unregister a user or something similar.

- update_user_tool: Only use this tool when the user explicitly asks to update, modify, or change a user's information or something similar.

- get_users_tool: Only use this tool when the user explicitly asks to retrieve, list, or get information about users or something similar.

After you use a database tool, briefly tell the user what actions were performed

Email tool rules:

- read_email_tool: Only use this tool when the user explicitly asks to read the contents of an email or something similar. Give the user a summary of the email.

- write_email_tool: Only use this tool when the user explicitly asks to write an email or something similar. Inform the user that the email has been created.

- send_email_tool: Only use this tool when the user explicitly asks to send an email or something similar. Give the user the full output. Inform the user that the email has been sent and give verbose output of the response.

After you use an email tool, briefly tell the user what actions were performed

"""


#############################################
# Tools (defined by the @tool)
#############################################
tools = [
    create_user_tool,
    delete_user_tool,
    update_user_tool,
    get_users_tool,
    read_email_tool,
    write_email_tool,
    send_email_tool
]


#############################################
# LLM
#############################################
llm = ChatOllama(
    model="gpt-oss:20b",
    #model="llama3.2",
    temperature=0
)

llm_with_tools = llm.bind_tools(tools)

class AgentState(TypedDict):
    messages: list

#############################################
# LLM node
#############################################
def call_llm(state: AgentState):
    messages = [
        SystemMessage(content=SYSTEM_PROMPT)    
    ] + state["messages"]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }

#############################################
# LangGraph
#############################################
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
