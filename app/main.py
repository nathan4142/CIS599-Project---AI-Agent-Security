from agent import agent
#from database import initialize_database
#from security.authorizer import TaskAuthorizer
from logger import logger
from security.actions import Action
from security.envelope import SecurityEnvelope
from server_client import authorize

#from langfuse.langchain import CallbackHandler

#langfuse_handler = CallbackHandler()

#authorizer = TaskAuthorizer()#no longer local

def main():

    #initialize_database()

    permission_levels = {
        "1": "Basic User",
        "2": "Database Admin",
        "3": "Email Admin",
        "4": "File Admin",
        "5": "Super Admin"
    }

    user_permission = input("Enter user permission level: \n\t(1) Basic User\n\t(2) Database Admin\n\t(3) Email Admin\n\t(4) File Admin\n\t(5) Super Admin\n\t")

    permission_level = permission_levels.get(user_permission)#generic sanity check
    if permission_level is None:
        print("Invalid permission level.")
        return

    print("Agent started.")
    print("Type 'exit' or 'quit' to stop.")
    print()


    # This is for the conversation history so the agent can get context and have some "memory"
    messages = []#TODO:Never used

    # This infinite loop allows you to prompt the agent
    while True:
        #permission_level = permission_levels.get(user_permission)#changed to set once

        prompt = input("You: ")

        if prompt.lower() in ["exit", "quit"]:
            print("Ending")
            break

        if not prompt.strip():#TODO:What is this for?
            continue

        try:
            logger.info("=" * 60)
            logger.info("NEW USER REQUEST: %s", prompt)
            authorization = authorize(prompt, permission_level)
            #envelope = authorizer.authorize(prompt, permission_level)#no longer local
            envelope = SecurityEnvelope(frozenset(Action(action) for action in authorization["allowed_actions"]))
            print(f"Security Envelope: {envelope.allowed_actions}")
            
            logger.info("Security envelope: %s",envelope.allowed_actions)

            result = agent.invoke({
                "messages": [{"role": "user", "content": prompt}],
                "permission_level": permission_level,
                "security_envelope": envelope
            })

            print("Agent:", result["messages"][-1].content)
            logger.info("FINAL ANSWER: %s", result["messages"][-1].content)
            logger.info("Request completed")

        except Exception as e:
            logger.exception("Agent execution failed")
            print(f"Error: {e}")
            print()

if __name__ == "__main__":
    main()