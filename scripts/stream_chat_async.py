#!/usr/bin/env python3
"""
Streaming Chat Completion — Asynchronous

Send a prompt to a Mistral model and display the response token-by-token
using the async streaming API. Useful for applications that need to handle
multiple concurrent requests or integrate with async frameworks.

Usage:
    python scripts/stream_chat_async.py "What is the best French cheese?"
    python scripts/stream_chat_async.py --model mistral-small-latest "Explain quantum computing"
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

import yaml

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client.factory import create_client
from src.messages.builder import build_messages
from src.streaming.chat import stream_chat_async
from src.streaming.handlers import print_stream_handler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def load_config(config_path: str) -> dict:
    """Load configuration from a YAML file."""
    with open(config_path, "r") as f:
        return yaml.safe_load(f) or {}


async def run(args: argparse.Namespace) -> None:
    """Run the async streaming chat completion."""
    # Load config file
    config = {}
    config_path = args.config or "config/default.yaml"
    if Path(config_path).exists():
        config = load_config(config_path)

    # CLI args override config
    model = args.model or config.get("model", "mistral-large-latest")
    temperature = args.temperature if args.temperature is not None else config.get("temperature")
    max_tokens = args.max_tokens if args.max_tokens is not None else config.get("max_tokens")
    system_message = args.system or config.get("system_message")

    # Initialize client
    client = create_client(api_key=args.api_key)

    # Build messages
    messages = build_messages(
        user_prompt=args.prompt,
        system_message=system_message,
    )

    # Stream the response
    logger.info("Model: %s | Temperature: %s | Max tokens: %s", model, temperature, max_tokens)
    print()

    full_response = await stream_chat_async(
        client=client,
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        on_token=print_stream_handler,
    )

    print("\n")
    logger.info("Response length: %d characters", len(full_response))


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "prompt",
        help="The user message to send to the model.",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Path to YAML config file (default: config/default.yaml).",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Model ID (e.g. mistral-large-latest). Overrides config.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Sampling temperature (0.0 - 1.0). Overrides config.",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=None,
        help="Maximum tokens to generate. Overrides config.",
    )
    parser.add_argument(
        "--system",
        default=None,
        help="System message to prepend. Overrides config.",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Mistral API key. Defaults to MISTRAL_API_KEY env var.",
    )
    args = parser.parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
