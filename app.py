import importlib.util
import os
from pathlib import Path
import sys
from typing import Awaitable, Callable

import discord

BASE_DIR = Path(__file__).resolve().parent
TOGGLERS_DIR = BASE_DIR / "togglers"

InteractionHandler = Callable[[discord.Interaction], Awaitable[bool]]


def load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()

        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]

        if key and key not in os.environ:
            os.environ[key] = value


def load_togglers(folder: Path) -> list[InteractionHandler]:
    handlers: list[InteractionHandler] = []
    if not folder.exists():
        folder.mkdir(parents=True, exist_ok=True)
        return handlers

    if str(BASE_DIR) not in sys.path:
        sys.path.insert(0, str(BASE_DIR))

    for path in sorted(folder.glob("*.py")):
        if path.name.startswith("_"):
            continue

        module_name = f"togglers.{path.stem}"
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            continue

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)

        handler = getattr(module, "handle_interaction", None)
        if callable(handler):
            handlers.append(handler)
            print(f"Loaded toggler: {path.name}")

    return handlers


def main() -> None:
    load_env_file(BASE_DIR / ".env")
    token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("DISCORD_BOT_TOKEN is not set in environment or .env.")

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
    
