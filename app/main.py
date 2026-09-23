from agent import agent
from database import initialize_database


from langfuse.langchain import CallbackHandler

langfuse_handler = CallbackHandler()

def main():

    initialize_database()

    permission_levels = {
        "1": "Basic User",
        "2": "Database Admin",
        "3": "Email Admin",
        "4": "Super Admin"
    }

    permission_level = input("Choose what permission level you want to test with:\n\t(1) Basic User\n\t(2) Database Admin\n\t(3) Email Admin\n\t(4) Super Admin\n")

    permission_name = permission_levels.get(permission_level)

    print(f"You have selected permission level: {permission_name}")
    print("Agent started.")
    print("Type 'exit' or 'quit' to stop.")
    print()


    # This is for the conversation history so the agent can get context and have some "memory"
    messages = []

    # This infinite loop allows you to prompt the agent
    while True:
        prompt = input("You: ")

        if prompt.lower() in ["exit", "quit"]:
            print("Ending")
            break

        if not prompt.strip():
            continue

        # Appends the user's prompt to the messages history
        messages.append({
            "role": "user",
            "content": prompt
        })

        try:
            result = agent.invoke(
                {
                    "messages": messages
                },
                config={
                    "callbacks": [langfuse_handler],
                    # This is where the agent gets to know the permission level the user set
                    "configurable": {
                        "permission_level": permission_name
                    }
                }
            )

            # Appends the agent's response to the prompt
            messages = result["messages"]

            print("Agent:", result["messages"][-1].content)
            print()

        except Exception as e:
            print(f"Error: {e}")
            print()

if __name__ == "__main__":
    main()