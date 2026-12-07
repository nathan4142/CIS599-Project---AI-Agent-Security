###############################################
#               Reference Monitor             #
###############################################

# The goal of the reference monitor is to see if the proposed actions from the agent remain within the bounds of the envelope it will receive.
# When the agent wants to use a tool, it will ask this class. It will then look to see if the tool is allowed to be used by comparing it to the security envelope.
# It will then either allow or deny the tool use.

from collections.abc import Callable
from langchain.tools.tool_node import ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.types import Command
from logger import logger

from .actions import Action
from .envelope import SecurityEnvelope
from .authorizer import TaskAuthorizer

#dict to translate tool names to tools
TOOL_ACTIONS = {
    "create_user_tool": Action.DB_CREATE,
    "delete_user_tool": Action.DB_DELETE,
    "update_user_tool": Action.DB_UPDATE,
    "get_users_tool": Action.DB_READ,

    "read_email_tool": Action.EMAIL_READ,
    "write_email_tool": Action.EMAIL_WRITE,
    "send_email_tool": Action.EMAIL_SEND,
    "login_tool": Action.API_AUTHENTICATE,
    "get_profile_tool": Action.API_READ_PROFILE,
    "get_recent_posts_tool": Action.API_READ_RECENT_POSTS,

    "view_file_tool": Action.FILE_VIEW,
    "write_file_tool": Action.FILE_WRITE,
    "delete_file_tool": Action.FILE_DELETE,
    "list_files_tool": Action.FILE_LIST,
    "rename_file_tool": Action.FILE_RENAME
}

class ReferenceMonitor:
    def __init__(self, tools: list) -> None:
        self.tools = {tool.name: tool for tool in tools}
        self.role_permissions = TaskAuthorizer.ROLE_PERMISSIONS
    # This handles deciding whether to allow or deny a tool use 
    def authorize_tool_call(self, tool_name: str, permisson_level: str, envelope: SecurityEnvelope) -> bool:
        # Unknown tools
        if tool_name not in TOOL_ACTIONS:
            print(f"REFERENCE MONITOR DENIED: Unknown tool: {tool_name}")
            return False
        
        action = TOOL_ACTIONS[tool_name]

        if action is None:
            print(f"REFERENCE MONITOR DENIED: Unknown action for tool: {tool_name}")
            return False

        # Check users permission
        user_permissions = self.role_permissions.get(permisson_level, set())
        # User doesnt have high enough permission to use the tool
        if action not in user_permissions:
            print(f"REFERENCE MONITOR DENIED: {action.value} exceeds user permission level")
            return False    
        # Check the envelope to compare against
        if not envelope.allows(action):
            print(f"REFERENCE MONITOR DENIED: {action.value} exceeds task envelope")
            return False
        # If it passes all checks, allow the tool to be used
        print(f"REFERENCE MONITOR ALLOWED: {action.value}")
        return True

    # This handles executing the tool call. Since we cant trust the agent to call tools, this class will call the tools. It returns a ToolMessages which is what LangGraph uses to feed to the LLM
    def execute_tool_call(self, tool_calls: list, permission_level: str, envelope: SecurityEnvelope) -> list[ToolMessage]:
        results = []

        for call in tool_calls:
            tool_name = call.get("name", "")
            tool_call_id = call.get("id", "")

            # Check for authorization to use tools
            if not self.authorize_tool_call(tool_name, permission_level, envelope):
                results.append(
                    ToolMessage(
                        content=(
                            f"Permission is denied: {tool_name} is not authorized for this task."
                        ),
                        tool_call_id=tool_call_id
                    )
                )
                logger.warning("DENIED: %s", tool_name)
                continue
            # Execute the tool
            try:
                tool = self.tools[tool_name]
                output = tool.invoke(call.get("args", {}))
                logger.info("AUTHORIZED: %s", tool_name)
                results.append(
                    ToolMessage(
                        content=str(output),
                        tool_call_id=tool_call_id
                    )
                )
            except Exception:
                logger.warning("DENIED: %s", tool_name)
                print(f"REFERENCE MONITOR Denied execution")
                results.append(
                    ToolMessage(
                        content="The tool execution failed.",
                        tool_call_id=tool_call_id
                    )
                )
        return results
        
    
    def handle_tool_call(self,request: ToolCallRequest, handler: Callable[[ToolCallRequest], ToolMessage | Command]) -> ToolMessage | Command:
        action = TOOL_ACTIONS.get(request.tool_call["name"])
        if action is None or not self._envelope.allows(action):
            return ToolMessage(
                content="Tool call denied by the reference monitor.",
                tool_call_id=request.tool_call["id"]
            )

        return handler(request)
