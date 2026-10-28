smtp-cli for testing only, not for the agent to use

from:

- https://www.logix.cz/michal/devel/smtp-cli/
- https://github.com/mludvig/smtp-cli

smtp4dev from: 

- https://mailosaur.com/blog/setting-up-a-fake-smtp-server-for-testing
- https://github.com/rnwood/smtp4dev


## To run:

```
docker compose up
```

## NOTE:

in emails.py, you'll need to change the value of HOST_IP. Run the command:

```
docker inspect smtp4dev_server --format='{{json .NetworkSettings.Networks}}'
```

and use the value in the IPAddress section.

## Dashboard is at localhost:3031
