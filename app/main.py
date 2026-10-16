from agent import agent
from database import initialize_database
from security.authorizer import TaskAuthorizer

#from langfuse.langchain import CallbackHandler

#langfuse_handler = CallbackHandler()

authorizer = TaskAuthorizer()

def main():

    initialize_database()

    permission_levels = {
        "1": "Basic User",
        "2": "Database Admin",
        "3": "Email Admin",
        "4": "Super Admin"
    }

    user_permission = input("Enter user permission level: \n\t(1) Basic User\n\t(2) Database Admin\n\t(3) Email Admin\n\t(4) Super Admin\n")
    
    print("Agent started.")
    print("Type 'exit' or 'quit' to stop.")
    print()


    # This is for the conversation history so the agent can get context and have some "memory"
    messages = []

    # This infinite loop allows you to prompt the agent
    while True:

        

        permission_level = permission_levels.get(user_permission)

        prompt = input("You: ")

        if prompt.lower() in ["exit", "quit"]:
            print("Ending")
            break

        if not prompt.strip():
            continue

        try:
            envelope = authorizer.authorize(prompt, permission_level)
            print(f"Security Envelope: {envelope.allowed_actions}")

            result = agent.invoke({
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "permission_level": permission_level,
                    "security_envelope": envelope
                }#,
                #config={
                #    "callback_handler": [langfuse_handler]
                #}
            )

            print("Agent:", result["messages"][-1].content)

        except Exception as e:
            print(f"Error: {e}")
            print()

if __name__ == "__main__":
    main()