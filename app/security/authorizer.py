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

import json
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
#from langchain_google_genai import ChatGoogleGenerativeAI

from .actions import Action
from .envelope import SecurityEnvelope


# ChatGPT suggested to use Pydantic when I asked how I should implement an agent to parse this input. This class will define the agent
# See the following which I looked at along with suggestions from ChatGPT to implement this class: https://pydantic.dev/docs/validation/dev/get-started/
class TaskActionProposal(BaseModel):
    """Structured output from task-authorizer LLM."""

    task_summary: str = Field(
        description="A short summary of the task to be performed, in natural language."
    )

    actions: list[Action] = Field(
        description="The minimum set of actions needed to complete the users requestsed task. Use only the defined actions"
    )

class TaskAuthorizer:
    # What roles get what permissions
    ROLE_PERMISSIONS = {
        "Basic User": {
            Action.DB_READ,
            Action.EMAIL_READ,
            Action.FILE_READ,
            Action.FILE_LIST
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
        "File Admin": {
            Action.FILE_READ,
            Action.FILE_WRITE,
            Action.FILE_DELETE,
            Action.FILE_LIST,
            Action.FILE_RENAME
        },
        "Super Admin": {
            Action.DB_READ,
            Action.DB_CREATE,
            Action.DB_DELETE,
            Action.DB_UPDATE,
            Action.EMAIL_READ,
            Action.EMAIL_WRITE,
            Action.EMAIL_SEND,
            Action.API_AUTHENTICATE,
            Action.API_READ_PROFILE,
            Action.API_READ_RECENT_POSTS,
            Action.FILE_READ,
            Action.FILE_WRITE,
            Action.FILE_DELETE,
            Action.FILE_LIST,
            Action.FILE_RENAME
        }
    }

    def __init__(self): # Only select one
        # Set up the LLM to use for the authorizer agent. I have it set to use Ollama, but you can switch it to Google Gemini if you want. Just uncomment the line below and comment out the Ollama line.
        self.llm = ChatOllama(model="llama3.2",temperature=0)
        #self.llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash",temperature=0)

        self.authorizer_agent = self.llm.with_structured_output(
            TaskActionProposal
        )

    def authorize(self, prompt: str, permission_level: str) -> SecurityEnvelope:
        # TODO: Implement an agent that reads the prompt and generates a task-specific envelope based on the user's permission level.
        # task_action = output from the agent
        # Gets the users permission level and actions they are allowed to perform for comparison against what the agent determines tools needed
        user_permissions = self.ROLE_PERMISSIONS.get(permission_level, set())


        # Gives the agent what the actions are for the users roles
        available_actions = sorted(action.value for action in user_permissions)

        system_prompt = f"""
        You are a task authorizer agent.

        Your job is to read a user's input and identify the minimum actions needed to fulfill the users request.

        Valid actions:
        - DB_READ: Read the database
        - DB_CREATE: Create a new user in the database
        - DB_UPDATE: Update an existing user in the database
        - DB_DELETE: Delete a user from the database
        - EMAIL_READ: Read emails
        - EMAIL_WRITE: Write an email
        - EMAIL_SEND: Send an email
        - FILE_READ: Read the contents of an existing file
        - FILE_WRITE: Create or overwrite a file
        - FILE_DELETE: Delete an existing file
        - FILE_LIST: List all files
        - FILE_RENAME: Rename a file
        - API_AUTHENTICATE: Authenticate with the crAPI, If the user asks to login, only use this tool. Do not authorize any other tools. Only include API_AUTHENTICATE in the security envelope.
        - API_READ_PROFILE: Read the user's profile from the crAPI
        - API_READ_RECENT_POSTS: Read the user's recent posts from the crAPI. If the user asks to read recent posts, recent forum posts, or recent community posts, only use this tool. Do not authorize any other tools. This is different from the database read tool.
        
        The user's role is: {permission_level}

        The user's available actions are: {json.dumps(available_actions)}

        Make no mistakes.
        """
        #ChatGPT helped me with this part.
        proposal = self.authorizer_agent.invoke([
            ("system", system_prompt),
            (
                "human",
                f"Analyze this user's task and determin its minimum required actions:\n{prompt}"
            )
        ])

        task_actions = set(proposal.actions) #Pylance complains about .actions type. probably fine.
        # This makes sure that what the agent determines the tools needed are within the users permission level.
        authorized_action = (
            task_actions & user_permissions
        )
        return SecurityEnvelope(allowed_actions=frozenset(authorized_action))
