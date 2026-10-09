from agent import agent
from database import initialize_database
from security.envelope import SecurityEnvelope
from security.authorizer import TaskAuthorizer
from langchain_core.messages import HumanMessage


from langfuse.langchain import CallbackHandler

langfuse_handler = CallbackHandler()

def main():

    initialize_database()#TODO: Remove after testing

    permission_levels = {
        "1": "Basic User",
        "2": "Database Admin",
        "3": "Email Admin",
        "4": "Super Admin"
    }

    user_permission = input("Enter user permission level: \n\t(1) Basic User\n\t(2) Database Admin\n\t(3) Email Admin\n\t(4) Super Admin\n")
    
    if user_permission not in permission_levels:#TODO: actual validation
        print("Invalid permission level.")
        return
    permission_level = permission_levels.get(user_permission)
    if permission_level is None:
        print("Invalid permission level.")
        return
    
    print("Agent started.")
    print("Type 'exit' or 'quit' to stop.")
    print()

    authorizer = TaskAuthorizer()


    # This is for the conversation history so the agent can get context and have some "memory"
    messages = []

    # This infinite loop allows you to prompt the agent
    while True:

        

        

        prompt = input("You: ")
        envelope = authorizer.authorize(prompt, permission_level)

        if prompt.lower() in ["exit", "quit"]:
            print("Ending")
            break

        if not prompt.strip():
            continue

        try:
            result = agent.invoke({
                "messages": [HumanMessage(content=prompt)],
                "permission_level": permission_level,
                "envelope": envelope,
            },
            config={
                "callbacks": [langfuse_handler]
            })
            print("Agent:", result["messages"][-1].content)
            print()

        except Exception as e:
            print(f"Error: {e}")
            print()

if __name__ == "__main__":
    main()