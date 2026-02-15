#!/usr/bin/env python3
"""
Minimal example: Streaming chat completion with Mistral AI.

This shows the simplest possible usage of the streaming API.
Set your MISTRAL_API_KEY environment variable before running.

    export MISTRAL_API_KEY="your_key_here"
    python examples/basic_usage.py
"""

import os

from mistralai import Mistral
from mistralai.models import UserMessage


def main():
    client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])

    # Stream tokens to stdout as they arrive
    for chunk in client.chat.stream(
        model="mistral-large-latest",
        messages=[UserMessage(content="What is the best French cheese?")],
    ):
        token = chunk.data.choices[0].delta.content
        if token is not None:
            print(token, end="", flush=True)

    print()  # Final newline


if __name__ == "__main__":
    main()
