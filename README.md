# CIS599-Project - Securing AI Agents Against Tool & Privilege Abuse Proposal

## Setup
Install Docker Desktop and WSL if using Windows. If using linux, only the official Docker package is required.

Install required packages using 'pip install -r requirements.txt' (command may differ, depending on Python environment)

To set up the email server, reference: "smtp/README.md"


## Recommended Visual Studio Extensions
SQLite Viewer - view the database in VS

...more soon



# Run project
Open Docker Desktop if using Windows

Open PowerShell(or terminal), navigate to the repo folder


## Download local Agents
run `docker exec -it ollama ollama pull gpt-oss:20b` (~14GB) and `docker exec -it ollama ollama pull llama3.2` (~4GB)

By default, 'app/agent.py' uses gpt-oss:20b, and 'app/security/authorizer.py' uses llama3.2, but this can be changed by commenting out one model and uncommenting out another.


## Set up online Gemini Agents (optional)
Navigate to https://aistudio.google.com/

Sign in/create account

Navigate to dashboard

Select 'API Keys' in the left navigation bar

Select the hyperlink under key for your selected project

Add key to .env as 'GOOGLE_API_KEY="your_api_key_here"' 

Uncomment desired agent in 'app/agent.py' and/or 'app/security/authorizer.py' 


## Build Agent Containers
run `docker compose up -d ollama` 

run `docker compose build agent` 


## Run the Project
run the LangGraph agent with `docker compose run --rm agent` 

## Run the Website ('pip install -r requirements.txt' for flask)
in CIS599-Project\app, run `python app.py`
Open http://127.0.0.1:5000

# Helpful commands
## To start/stop all Docker containers
run `docker compose start` or `docker compose stop` 


## To clean database
In a terminal, run `docker compose run --rm agent python clean_database.py` 

## Setup for crAPI
`$ cd .\app\crAPI\crAPI-main\deploy\docker`
`$ docker compose pull`
`$ docker compose -f docker-compose.yml --compatibility up -d`
Navigate to http://localhost:8888
Email server is at http://localhost:8025
Create a test email. Doesn't have to be your real email. The confirmation will be sent to the email server.
Before you can use all the other api's, first when you run the agent you need to say something like "log into my account test@example.com with password Password1!" then after that, you can prompt something like "Get my profile" or "Get the 5 most recent forum posts, Show me each post's title, content, author nickname, and creation date"

# Project overview
## Goals

This project, proposed by George’s ChatGPT instance, seeks to answer the question “How can we detect when an AI agent's sequence of actions is becoming malicious, even though each individual action appears legitimate?”. The project would involve designing and testing a security monitor to detect and project when an AI Agent’s behavioral trajectory becomes suspicious. It would also involve hardening the AI agent against abuse. The goal would be to create a tool that would be able to detect when an AI agent is being abused.

## Tasks

### Create an AI Agent
In order to test the security of an AI Agent, we must build one that we can test against. Research into how to build an AI agent will be necessary along with determining what we want the agent to do. We would want to create an agent that would have access to file tools, database tools and communication tools. OWASP has also created open-source AI agents that are intentionally vulnerable. The AI agent should work under a clearly defined role and permission set so there is a known baseline.

### Define Suspicious Trajectory
The core of this project is defining what makes a sequence of actions suspicious when each individual action is within the agent's permitted scope. We will need to define sequences of non-malicious actions that allow for malicious behavior to watch for (i.e. privilege escalation over time, cross-domain transitions, and temporal/argument anomalies).

### Create Monitoring and Detection Tools

We need to create tools that can monitor what the AI agent is doing and what steps it takes. We would need to see what tools the agent is using, if it escalates its privileges and be able to detect anomalous behavior. Although each step on its own might appear benign, certain series of events could indicate malicious activity. We would use a logging-based monitor system that lists the order of actions, resources accessed and permission level used.

### Create Test Cases to Run Against the Agent

Using OWASPS LISTS “Agentic AI – Threats and Mitigations”, we can model test cases to test against the AI Agent and see how effective the monitoring tools we created are. We can use this information to tune our detection strategies to more effectively secure the AI agent
Evaluate Effectiveness of the Model/Monitoring tool
When running test cases, we would need to analyze how often the monitoring tool picks up on malicious activity (and how many individual processes it took to get to that point). We will also be interested in false positives and false negatives. For the purposes of this project, we will stick to strictly monitoring and alerting rather than taking prevention steps.

### Tune Agent and Tool

After evaluation, the monitoring tool should be tuned in order to increase effectiveness. We will keep a snapshot of each iteration as well as a report of that version’s effectiveness “score” and try to determine what configurations and settings are best to accomplish our task. It is possible that the optimal way to configure this tool is to have dynamic settings that can be manually or automatically adjusted based on the use case of the agent it is attached to. After tuning, rerun test cases, evaluations, and tuning.


## Resources

https://genai.owasp.org/resource/agenti11c-ai-threats-and-mitigations/ 

https://www.cyber.gov.au/business-government/secure-design/artificial-intelligence/careful-adoption-of-agentic-ai-services 

https://arxiv.org/abs/2608.01558 

https://atlas.mitre.org/

https://www.nccoe.nist.gov/sites/default/files/2026-02/accelerating-the-adoption-of-software-and-ai-agent-identity-and-authorization-concept-paper.pdf

https://arxiv.org/abs/2601.11893

https://arxiv.org/abs/2603.28166

https://arxiv.org/abs/2603.22853

https://arxiv.org/abs/2604.03131

https://genai.owasp.org/initiatives/ai-security-solutions/

https://genai.owasp.org/agentic-sldc/ 

https://attack.mitre.org/

https://github.com/OWASP/www-project-top-10-for-large-language-model-applications

https://genai.owasp.org/resource/insecure-agent-samples/ 

Read the following over ollama agent logging:

https://docs.ollama.com/troubleshooting

^^ This discusses the built in logs that are collected when an agent is run. While these logs will be useful in regards to the setup of the agent, it will not help with the end goal of the project.

https://langfuse.com/integrations/model-providers/ollama

^^ This is over langfuse, which can keep a log of chat history. It is what we’re planning to use for logging currently and this link is integration instructions.

https://www.splunk.com/en_us/blog/artificial-intelligence/splunk-technology-add-on-for-ollama.html

^^ This is about a splunk add-on which offers detection for certain ai agent activity. Less helpful for minimum viable product, but something to look into later on if there’s time.

Read the following over privilege abuse:

https://adversa.ai/blog/owasp-asi03-identity-privilege-abuse-in-ai-agents/

^^ This talks about privilege abuse in ai and how it differs from human identity. This gives an idea of what we will be looking for and our attack vector options.

https://willvelida.medium.com/preventing-identity-and-privilege-abuse-in-ai-agents-e2ea7478bc22

^^ This article is about someone’s own project involving securing an AI against privilege abuse. 
