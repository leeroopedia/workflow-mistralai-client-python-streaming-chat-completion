"""
Core streaming chat completion.

Implements synchronous and asynchronous streaming chat completion using
the Mistral SDK's Server-Sent Events (SSE) interface.
"""

import logging
from typing import Callable, List, Optional

from mistralai import Mistral

from src.messages.builder import ChatMessage

logger = logging.getLogger(__name__)


def stream_chat(
    client: Mistral,
    model: str,
    messages: List[ChatMessage],
    temperature: Optional[float] = None,
    top_p: Optional[float] = None,
    max_tokens: Optional[int] = None,
    on_token: Optional[Callable[[Optional[str]], None]] = None,
) -> str:
    """Stream a chat completion synchronously, yielding tokens as they arrive.

    Opens a streaming SSE connection to the Mistral API, iterates over
    each chunk, and invokes the on_token callback for each delta.

    Args:
        client: Initialized Mistral client.
        model: Model identifier (e.g. "mistral-large-latest").
        messages: List of chat messages.
        temperature: Sampling temperature (0.0 - 1.0).
        top_p: Nucleus sampling parameter.
        max_tokens: Maximum tokens to generate.
        on_token: Optional callback invoked with each token string.

    Returns:
        The complete assembled response text.
    """
    logger.info("Starting streaming chat completion with model=%s", model)

    stream_kwargs = {"model": model, "messages": messages}
    if temperature is not None:
        stream_kwargs["temperature"] = temperature
    if top_p is not None:
        stream_kwargs["top_p"] = top_p
    if max_tokens is not None:
        stream_kwargs["max_tokens"] = max_tokens

    collected_tokens: list[str] = []

    for chunk in client.chat.stream(**stream_kwargs):
        token = chunk.data.choices[0].delta.content
        if token is not None:
            collected_tokens.append(token)
        if on_token:
            on_token(token)

    full_response = "".join(collected_tokens)
    logger.info(
        "Streaming complete. Received %d tokens (%d chars)",
        len(collected_tokens),
        len(full_response),
    )
    return full_response


async def stream_chat_async(
    client: Mistral,
    model: str,
    messages: List[ChatMessage],
    temperature: Optional[float] = None,
    top_p: Optional[float] = None,
    max_tokens: Optional[int] = None,
    on_token: Optional[Callable[[Optional[str]], None]] = None,
) -> str:
    """Stream a chat completion asynchronously, yielding tokens as they arrive.

    Opens an async streaming SSE connection to the Mistral API, iterates over
    each chunk, and invokes the on_token callback for each delta.

    Args:
        client: Initialized Mistral client.
        model: Model identifier (e.g. "mistral-large-latest").
        messages: List of chat messages.
        temperature: Sampling temperature (0.0 - 1.0).
        top_p: Nucleus sampling parameter.
        max_tokens: Maximum tokens to generate.
        on_token: Optional callback invoked with each token string.

    Returns:
        The complete assembled response text.
    """
    logger.info("Starting async streaming chat completion with model=%s", model)

    stream_kwargs = {"model": model, "messages": messages}
    if temperature is not None:
        stream_kwargs["temperature"] = temperature
    if top_p is not None:
        stream_kwargs["top_p"] = top_p
    if max_tokens is not None:
        stream_kwargs["max_tokens"] = max_tokens

    collected_tokens: list[str] = []

    response = await client.chat.stream_async(**stream_kwargs)
    async for chunk in response:
        token = chunk.data.choices[0].delta.content
        if token is not None:
            collected_tokens.append(token)
        if on_token:
            on_token(token)

    full_response = "".join(collected_tokens)
    logger.info(
        "Async streaming complete. Received %d tokens (%d chars)",
        len(collected_tokens),
        len(full_response),
    )
    return full_response
