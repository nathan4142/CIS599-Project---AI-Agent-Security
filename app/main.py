from agent import agent

def main():
    result = agent.invoke({
        "prompt": "Say hello world to let me know you are working",
        "response": ""
    })

    print(result["response"])


if __name__ == "__main__":
    main()