"""
Message payload builder.

Constructs properly formatted message lists for the Mistral chat API,
supporting system messages, user prompts, and conversation history.
"""

import logging
from typing import List, Optional

from mistralai.models import (
    AssistantMessage,
    SystemMessage,
    UserMessage,
)

logger = logging.getLogger(__name__)

# Type alias for messages accepted by the chat API
ChatMessage = SystemMessage | UserMessage | AssistantMessage


def build_messages(
    user_prompt: str,
    system_message: Optional[str] = None,
    conversation_history: Optional[List[ChatMessage]] = None,
) -> List[ChatMessage]:
    """Build a message list for the Mistral chat API.

    Args:
        user_prompt: The user's current message text.
        system_message: Optional system instruction to prepend.
        conversation_history: Optional prior messages for multi-turn context.

    Returns:
        List of message objects ready for the chat.stream() call.
    """
    messages: List[ChatMessage] = []

    if conversation_history:
        messages.extend(conversation_history)
        # Only add system message if starting a fresh conversation
    elif system_message:
        messages.append(SystemMessage(content=system_message))

    messages.append(UserMessage(content=user_prompt))
    logger.debug("Built message payload with %d messages", len(messages))
    return messages
