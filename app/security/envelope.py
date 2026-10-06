from dataclasses import dataclass
from typing import FrozenSet
from .actions import Action

# Idea of using dataclass and frozen sets came from ChatGPT when asked what the structure should look like. I then looked into each one and how to implement them.
# It suggested using a dataclass which is a class meant to design and store data. It suggested to make it immutable by using frozen sets and attributes

@dataclass(frozen=True)
class SecurityEnvelope:
    #immutable collection
    allowed_actions: FrozenSet[Action]

    def allows(self, action: Action) -> bool:
        return action in self.allowed_actions



# You can create a security envelope like this:
# envelope = SecurityEnvelope(
#   allowed_actions=frozenset({
#      Action.DB_READ,
#      Action.DB_CREATE,
#   })
# )

# To check for the reference monitor, it looks like this:
# if envelope.allows(Action.DB_READ):
#   Allow it to use the tool
# else:
#   Deny the tool use