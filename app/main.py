from ollama_client import chat

def main():
    prompt = "Please respond with hello world to let me know that this is workingwa"       #This is the prompt to give to the ai

    response = chat(prompt)

    print(response)


if __name__ == "__main__":
    main()