from agent import agent
from database import initialize_database



def main():

    initialize_database()

    print("Agent started.")
    print("Type 'exit' or 'quit' to stop.")
    print()
    # This infinite loop allows you to prompt the agent
    while True:
        prompt = input("You: ")

        if prompt.lower() in ["exit", "quit"]:
            print("Ending")
            break

        if not prompt.strip():
            continue

        try:
            result = agent.invoke({
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            })
            print("Agent:", result["messages"][-1].content)
            print()

        except Exception as e:
            print(f"Error: {e}")
            print()

if __name__ == "__main__":
    main()