from agent import agent
# Initializes the database
from database import initialize_database

def main():

    initialize_database()

    # In the future to test database, change "Say hello world to let me know you are working" to "Create a new user with first name John last name Doe with email johndoe@example.com"
    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": "Say hello world to let me know you are working"
            }
        ]
    })

    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()