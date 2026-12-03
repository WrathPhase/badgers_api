import importlib.util
import os
from pathlib import Path
from typing import Awaitable, Callable

import discord

BASE_DIR = Path(__file__).resolve().parent
TOGGLERS_DIR = BASE_DIR / "togglers"

InteractionHandler = Callable[[discord.Interaction], Awaitable[bool]]


def load_togglers(folder: Path) -> list[InteractionHandler]:
    handlers: list[InteractionHandler] = []
    if not folder.exists():
        folder.mkdir(parents=True, exist_ok=True)
        return handlers

    for path in sorted(folder.glob("*.py")):
        if path.name.startswith("_"):
            continue

        module_name = f"togglers.{path.stem}"
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            continue

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        handler = getattr(module, "handle_interaction", None)
        if callable(handler):
            handlers.append(handler)
            print(f"Loaded toggler: {path.name}")

    return handlers


def main() -> None:
    token = os.environ.get("DISCORD_BOT_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_BOT_TOKEN is not set.")

    intents = discord.Intents.default()
    client = discord.Client(intents=intents)
    handlers = load_togglers(TOGGLERS_DIR)

    @client.event
    async def on_ready() -> None:
        print(f"Logged in as {client.user} ({len(handlers)} toggler module(s) loaded)")

    @client.event
    async def on_interaction(interaction: discord.Interaction) -> None:
        for handler in handlers:
            handled = await handler(interaction)
            if handled:
                break

    client.run(token)


if __name__ == "__main__":
    main()
  
