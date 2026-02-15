"""
Stream chunk handlers.

Provides callback-style handlers for processing streaming chunks,
including printing to stdout and collecting into a complete response.
"""

import sys
from typing import Optional


def print_stream_handler(token: Optional[str]) -> None:
    """Print each token to stdout as it arrives.

    Args:
        token: The incremental text token, or None for non-content events.
    """
    if token is not None:
        print(token, end="", flush=True)


def collect_stream_handler(token: Optional[str], accumulator: list) -> None:
    """Collect tokens into an accumulator list.

    Args:
        token: The incremental text token, or None for non-content events.
        accumulator: A list to append non-None tokens to.
    """
    if token is not None:
        accumulator.append(token)
