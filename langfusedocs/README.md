The .env needs to be populated with API keys
The docker-compose file needs to go inside the langfuse folder (replace the existing one)

for api keys follow:

in PowerShell, make sure you're in:
C:\Users\YOURNAME\CIS599-project\langfuse

Now run:
docker compose up

A lot of text will start scrolling.
That is normal.
Docker is doing roughly this:

Downloading Langfuse image
Downloading PostgreSQL
Downloading ClickHouse
Downloading Redis
Downloading MinIO
Creating Docker networks
Creating storage volumes
Starting containers
Starting Langfuse

The first launch is the slowest because Docker needs to download everything.

Langfuse says that after the containers initialize, the web service should become ready and the UI will be available on port 3000.

Once startup has completed, open your browser and go to:

http://localhost:3000

You should see the Langfuse login/sign-up page.

Leave that PowerShell window running for now.

Create your Langfuse account\
At:
http://localhost:3000

choose:

Sign up
Create your local account.
This account exists inside your locally hosted Langfuse installation.
Then create an organization if prompted.

Something like:
My Local AI
Then create a project:
Ollama Agent

You'll end up inside the Langfuse dashboard.

Create Langfuse API keys
Inside your Langfuse project, find the project settings/API keys section.
Create a new API key pair.
You'll get two values resembling:

Public Key
pk-lf-xxxxxxxxxxxxxxxx

Secret Key
sk-lf-xxxxxxxxxxxxxxxx