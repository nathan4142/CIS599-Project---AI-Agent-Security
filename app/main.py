from agent import agent
from database import initialize_database

from langfuse.langchain import CallbackHandler


def main():

    initialize_database()

    print("AI Agent started.")
    print("Type 'exit' or 'quit' to stop.")
    print()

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
    langfuse_handler = CallbackHandler()

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Say hello world to let me know you are working"
                }
            ]
        },
        config={
            "callbacks": [langfuse_handler]
        }
    )

        except Exception as e:
            print(f"ErrorL {e}")
            print()

if __name__ == "__main__":
    main()