# badgers-api

a friggin' self hosted discord bot written in python (`discord.py`) to handle role toggles from button interactions ( aka `discohook` webhook stuff like dat). built it to keep my server clean without relying on bloated public bots or giving third party dashboards access to my token.

# what it does

- listens for component interactions matching `role:<role_id>` and toggles the role on the member

- replies ephemerally so role channels don't get cluttered with confirmation spam

- runs on default gateway intents with minimal permissions (`manage_roles` only)

# python version

- python 3.10+
