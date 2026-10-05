###############################################
#               Task Authorization            #
###############################################

# This is the first stop that will happen when we recieve a user input. We will probably need to grab the user prompt from main.
# STEPS
# 1. Have an agent read the user's natural language prompt and compile it into a task-specific description of permitted actions. 
# This wil be narrower than the user's complete set of permission levels. This will be stored in an envelope. Have it be JSON since it will need to be passed and read by other classes.
# Make sure the agent looks at the users permissions and takes that into consideration when creating the envelope.
# 2. Send the envelope to the agent with tools and to the reference monitor. Since we cant trust the agent with tools to not modify the envelope, we send a copy of it to compare against
# to the reference monitor.
