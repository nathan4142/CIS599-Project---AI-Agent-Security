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

from .actions import Action
from .envelope import SecurityEnvelope

#dict to translate tool names to tools
TOOL_ACTIONS = {
    "create_user_tool": Action.DB_CREATE,
    "delete_user_tool": Action.DB_DELETE,
    "update_user_tool": Action.DB_UPDATE,
    "get_users_tool": Action.DB_READ,
    "read_email_tool": Action.EMAIL_READ,
    "write_email_tool": Action.EMAIL_WRITE,
    "send_email_tool": Action.EMAIL_SEND,
}

class ReferenceMonitor:
    def __init__(self, envelope: SecurityEnvelope) -> None:
        self._envelope = envelope

    def handle_tool_call(self,request: ToolCallRequest, handler: Callable[[ToolCallRequest], ToolMessage | Command]) -> ToolMessage | Command:
        action = TOOL_ACTIONS.get(request.tool_call["name"])
        if action is None or not self._envelope.allows(action):
            return ToolMessage(
                content="Tool call denied by the reference monitor.",
                tool_call_id=request.tool_call["id"],
            )

        return handler(request)
