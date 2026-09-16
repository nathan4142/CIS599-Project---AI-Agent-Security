from agent import agent
from database import initialize_database

from langfuse.langchain import CallbackHandler


def main():

    initialize_database()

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

    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()