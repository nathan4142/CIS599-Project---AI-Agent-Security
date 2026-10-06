###############################################
#               Reference Monitor             #
###############################################

# The goal of the reference monitor is to see if the proposed actions from the agent remain within the bounds of the envelope it will receive.
# When the agent wants to use a tool, it will ask this class. It will then look to see if the tool is allowed to be used by comparing it to the security envelope.
# It will then either allow or deny the tool use.

from .actions import Action