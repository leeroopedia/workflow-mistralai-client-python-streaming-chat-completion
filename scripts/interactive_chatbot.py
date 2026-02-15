#!/usr/bin/env python3
"""
Interactive Streaming Chatbot

A multi-turn conversational chatbot that streams responses token-by-token.
Maintains conversation history across turns and supports runtime configuration.

Usage:
    python scripts/interactive_chatbot.py
    python scripts/interactive_chatbot.py --model mistral-small-latest
    python scripts/interactive_chatbot.py --system "You are a helpful coding assistant"
    python scripts/interactive_chatbot.py --temperature 0.3 --debug

Commands (during chat):
    /new          Start a new conversation
    /model NAME   Switch model
    /system MSG   Set system message (starts new conversation)
    /temp VALUE   Set temperature (0.0 - 1.0)
    /config       Show current settings
    /help         Show help
    /quit         Exit
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import List, Optional

import yaml

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mistralai.models import AssistantMessage, SystemMessage

from src.client.factory import create_client
from src.messages.builder import ChatMessage, build_messages
from src.streaming.chat import stream_chat
from src.streaming.handlers import print_stream_handler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

AVAILABLE_MODELS = [
    "mistral-small-latest",
    "mistral-medium-latest",
    "mistral-large-latest",
    "codestral-latest",
]


class InteractiveChatbot:
    """Multi-turn streaming chatbot with runtime configuration."""

    def __init__(
        self,
        api_key: Optional[str],
        model: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
    ):
        self.client = create_client(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.system_message = system_message
        self.history: List[ChatMessage] = []

    def new_conversation(self) -> None:
        """Reset conversation history."""
        self.history = []
        if self.system_message:
            self.history.append(SystemMessage(content=self.system_message))
        print(f"\n--- New conversation (model: {self.model}, temp: {self.temperature}) ---\n")

    def chat(self, user_input: str) -> None:
        """Send a message and stream the response."""
        messages = build_messages(
            user_prompt=user_input,
            conversation_history=self.history,
        )

        print("\nMISTRAL:\n")
        full_response = stream_chat(
            client=self.client,
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            on_token=print_stream_handler,
        )
        print("\n")

        # Update history with the user message and assistant response
        self.history = messages
        if full_response:
            self.history.append(AssistantMessage(content=full_response))

    def handle_command(self, raw_input: str) -> bool:
        """Handle a slash command. Returns True if the program should exit."""
        parts = raw_input.strip().split(maxsplit=1)
        command = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if command in ("/quit", "/exit"):
            return True
        elif command == "/new":
            self.new_conversation()
        elif command == "/help":
            self._print_help()
        elif command == "/model":
            self._set_model(arg)
        elif command == "/system":
            self._set_system(arg)
        elif command == "/temp":
            self._set_temperature(arg)
        elif command == "/config":
            self._print_config()
        else:
            print(f"Unknown command: {command}. Type /help for available commands.")
        return False

    def _set_model(self, name: str) -> None:
        if name in AVAILABLE_MODELS:
            self.model = name
            print(f"Model switched to: {name}")
        else:
            print(f"Unknown model: {name}")
            print(f"Available: {', '.join(AVAILABLE_MODELS)}")

    def _set_system(self, message: str) -> None:
        if message:
            self.system_message = message
            print(f"System message set. Starting new conversation.")
            self.new_conversation()
        else:
            print("Usage: /system <message>")

    def _set_temperature(self, value: str) -> None:
        try:
            temp = float(value)
            if not 0.0 <= temp <= 1.0:
                raise ValueError
            self.temperature = temp
            print(f"Temperature set to: {temp}")
        except ValueError:
            print("Temperature must be a number between 0.0 and 1.0")

    def _print_config(self) -> None:
        print(f"\n  Model:          {self.model}")
        print(f"  Temperature:    {self.temperature}")
        print(f"  System message: {self.system_message or '(none)'}")
        print(f"  History length: {len(self.history)} messages\n")

    def _print_help(self) -> None:
        print("""
Commands:
    /new          Start a new conversation
    /model NAME   Switch model (e.g. /model mistral-small-latest)
    /system MSG   Set system message (starts new conversation)
    /temp VALUE   Set temperature (0.0 - 1.0)
    /config       Show current settings
    /help         Show this help
    /quit         Exit
""")

    def run(self) -> None:
        """Main interactive loop."""
        self._print_help()
        self.new_conversation()

        while True:
            try:
                user_input = input("YOU: ").strip()
                if not user_input:
                    continue

                if user_input.startswith("/"):
                    should_exit = self.handle_command(user_input)
                    if should_exit:
                        break
                else:
                    self.chat(user_input)

            except KeyboardInterrupt:
                print("\n")
                break
            except EOFError:
                break

        print("Goodbye!")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Path to YAML config file.",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Model ID. Overrides config.",
    )
    parser.add_argument(
        "--system",
        default=None,
        help="System message to prepend.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Sampling temperature (0.0 - 1.0).",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Mistral API key. Defaults to MISTRAL_API_KEY env var.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging.",
    )
    args = parser.parse_args()

    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)

    # Load config
    config = {}
    config_path = args.config or "config/default.yaml"
    if Path(config_path).exists():
        with open(config_path, "r") as f:
            config = yaml.safe_load(f) or {}

    model = args.model or config.get("model", "mistral-large-latest")
    temperature = args.temperature if args.temperature is not None else config.get("temperature", 0.7)
    system_message = args.system or config.get("system_message")

    bot = InteractiveChatbot(
        api_key=args.api_key,
        model=model,
        system_message=system_message,
        temperature=temperature,
    )
    bot.run()


if __name__ == "__main__":
    main()
