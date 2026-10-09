###############################################
#               Task Authorization            #
###############################################

# This is the first stop that will happen when we recieve a user input. We will probably need to grab the user prompt from main.
# STEPS
# 1. Have an agent read the user's natural language prompt and compile it into a task-specific description of permitted actions. 
# This wil be narrower than the user's complete set of permission levels. This will be stored in an envelope. Have it be JSON since it will need to be passed and read by other classes.
# Make sure the agent looks at the users permissions and takes that into consideration when creating the envelope.
# 2. Send the envelope to the agent with tools and to the reference monitor. Since we cant trust the agent with tools to not modify the envelope, we send a copy of it to compare against
# to the reference monitor.

from .actions import Action
from .envelope import SecurityEnvelope

class TaskAuthorizer:
    # What roles get what permissions
    ROLE_PERMISSIONS = {
        "Basic User": {
            Action.DB_READ,
            Action.EMAIL_READ
        },
        "Database Admin": {
            Action.DB_READ,
            Action.DB_CREATE,
            Action.DB_DELETE,
            Action.DB_UPDATE
        },
        "Email Admin": {
            Action.EMAIL_READ,
            Action.EMAIL_WRITE,
            Action.EMAIL_SEND
        },
        "Super Admin": {
            Action.DB_READ,
            Action.DB_CREATE,
            Action.DB_DELETE,
            Action.DB_UPDATE,
            Action.EMAIL_READ,
            Action.EMAIL_WRITE,
            Action.EMAIL_SEND
        }
    }

    def authorize(self, prompt: str, permission_level: str) -> SecurityEnvelope:
        # TODO: Implement an agent that reads the prompt and generates a task-specific envelope based on the user's permission level.
        # task_action = output from the agent
        # Gets the users permission level and actions they are allowed to perform for comparison against what the agent determines tools needed
        user_permissions = self.ROLE_PERMISSIONS.get(permission_level, set())

        task_action = self.ROLE_PERMISSIONS.get("Super Admin", set())

        # This makes sure that what the agent determines the tools needed are within the users permission level.
        authorized_action = (
            task_action & user_permissions
        )
        return SecurityEnvelope(allowed_actions=frozenset(authorized_action))
