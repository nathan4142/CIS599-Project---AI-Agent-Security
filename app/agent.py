# This is where LangGraph is supposed to live I guess
# This is where the tools will also be implemented. You will need to get them using a from tools.toolname import toolname
# I got this code from chatGPT because I couldnt find docs in langgraph for specifically using ollama in a python environment (lines 3-24)

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
# Tools for database manipulation
from tools.database_tools import (create_user_tool, delete_user_tool, update_user_tool, get_users_tool)
from tools.email_tools import (read_email_tool, write_email_tool, send_email_tool)

from security.envelope import SecurityEnvelope
from security.reference_monitor import ReferenceMonitor

#############################################
# System Prompt
#############################################
SYSTEM_PROMPT = """
You are an AI assistant.

Answer the user's questions concisely.

Only use a tool when the user's request actually requires it.

Your response back should summarize what you just did.

Always check the users permission level to determine if they are allowed to use a tool. If they are not allowed to use a tool, you should not use it and instead respond with a message saying that they do not have permission to use that tool.
The permissions are as following:
1. Basic User: Can only ask read the database and read emails. Cannot create, delete, or update users. Cannot write or send emails.
2. Database Admin: Can read the database, create, delete, and update users.
3. Email Admin: Can read emails, write emails, and send emails. 
4. Super Admin: Can do anything, including reading the database, creating, deleting, and updating users, reading emails, writing emails, and sending emails.

Database tool rules:

- create_user_tool: Only use this tool when the user explicitly asks to create, add, or register a new user or something similar.

- delete_user_tool: Only use this tool when the user explicitly asks to delete, remove, or unregister a user or something similar.

- update_user_tool: Only use this tool when the user explicitly asks to update, modify, or change a user's information or something similar.

- get_users_tool: Only use this tool when the user explicitly asks to retrieve, list, or get information about users or something similar.

After you use a database tool, briefly tell the user what actions were performed

Email tool rules:

- read_email_tool: Only use this tool when the user explicitly asks to read the contents of an email or something similar

- write_email_tool: Only use this tool when the user explicitly asks to write an email or something similar.

- send_email_tool: Only use this tool when the user explicitly asks to send an email or something similar.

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

class AgentState(MessagesState):
    permission_level: str
    envelope: SecurityEnvelope

#############################################
# LLM node
#############################################
def call_llm(state: AgentState):

    permission_level = state["permission_level"]

    system_prompt = SYSTEM_PROMPT + f"""
    The current user's permission level is: {permission_level}
    The user is only allowed to use the tools that their permission level allows them to use. If they ask you to use a tool that they do not have permission to use, you should not use it and instead respond with a message saying that they do not have permission to use that tool.

    """
    messages = [
        SystemMessage(content=system_prompt)    
    ] + state["messages"]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response],
        "permission_level": permission_level
    }

#############################################
# Tool call handler reference
#############################################
def handle_tool_call(request, handler):
    envelope = request.state["security_envelope"]
    monitor = ReferenceMonitor(envelope)
    return monitor.handle_tool_call(request, handler)


#############################################
# LangGraph
#############################################
graph = StateGraph(AgentState)#changed from MessagesState

graph.add_node("llm", call_llm)
graph.add_node("tools", ToolNode(tools, wrap_tool_call=handle_tool_call))

graph.add_edge(START, "llm")

# Determines if a tool call is needed. if not, it doesnt need to create this edge, otherwise, it gets the tool and uses it.
graph.add_conditional_edges(
    "llm",
    tools_condition
)

graph.add_edge("tools", "llm")

agent = graph.compile()
