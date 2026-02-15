# Mistral AI Streaming Chat Completion

> Stream chat responses token-by-token from Mistral AI models using Server-Sent Events (SSE), enabling real-time display of generated text.

## Overview

### What is this?

This workflow shows how to receive AI-generated text incrementally as it is produced by Mistral's language models, rather than waiting for the entire response to finish. Tokens are delivered in real-time over a streaming connection, so your application can display output the moment it becomes available.

### Why use this?

Without streaming, users must wait for the full response before seeing any output. For long-form generation this creates a noticeable delay and a poor user experience. Streaming reduces perceived latency to near-zero — the first token appears almost immediately, and the rest flow in as a continuous stream of text.

### When to use this?

Use this workflow when building applications where users should see model output appear progressively:

**Example use cases:**
- Chat interfaces and conversational assistants
- Live coding assistants that generate code in real-time
- Content generation tools where users preview output as it is written
- Any scenario where perceived latency matters more than having the complete response at once

---

## Quick Start

### Prerequisites

- Python 3.10+
- A Mistral AI API key ([get one here](https://console.mistral.ai/))

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-mistralai-client-python-streaming-chat-completion.git
cd workflow-mistralai-client-python-streaming-chat-completion
pip install -r requirements.txt
```

### Set your API key

```bash
export MISTRAL_API_KEY="your_api_key_here"
```

### Basic Usage

```bash
# Single prompt with streaming output
python scripts/stream_chat.py "What is the best French cheese?"

# With a specific model
python scripts/stream_chat.py --model mistral-small-latest "Explain quantum computing"

# With a system message
python scripts/stream_chat.py --system "You are a helpful coding assistant" "Write a fibonacci function in Python"

# Interactive multi-turn chatbot
python scripts/interactive_chatbot.py
```

---

## Project Structure

```
workflow-mistralai-client-python-streaming-chat-completion/
├── README.md
├── requirements.txt
├── .env.example
├── config/
│   └── default.yaml              # Default model and generation parameters
├── src/
│   ├── __init__.py
│   ├── client/
│   │   ├── __init__.py
│   │   └── factory.py            # Mistral client initialization
│   ├── messages/
│   │   ├── __init__.py
│   │   └── builder.py            # Message payload construction
│   └── streaming/
│       ├── __init__.py
│       ├── chat.py               # Core streaming logic (sync + async)
│       └── handlers.py           # Token handler callbacks
├── scripts/
│   ├── stream_chat.py            # Sync streaming entry point
│   ├── stream_chat_async.py      # Async streaming entry point
│   └── interactive_chatbot.py    # Multi-turn interactive chatbot
└── examples/
    └── basic_usage.py            # Minimal working example
```

**Why this structure?** The workflow maps to the Mistral SDK's streaming lifecycle: **client initialization** → **message construction** → **stream consumption**. Each concern lives in its own module under `src/`, while `scripts/` provides ready-to-run entry points. This keeps the core logic reusable and the entry points thin.

---

## Configuration

Configuration is loaded from `config/default.yaml` and can be overridden by CLI arguments.

### Key Parameters

| Parameter | Description | Default | CLI Flag |
|-----------|-------------|---------|----------|
| `model` | Mistral model identifier | `mistral-large-latest` | `--model` |
| `temperature` | Sampling temperature (0.0 = deterministic, 1.0 = creative) | `0.7` | `--temperature` |
| `max_tokens` | Maximum tokens to generate (`null` = model default) | `null` | `--max-tokens` |
| `system_message` | System instruction prepended to the conversation | `null` | `--system` |

### Available Models

| Model | Description |
|-------|-------------|
| `mistral-small-latest` | Fast, cost-effective |
| `mistral-medium-latest` | Balanced performance |
| `mistral-large-latest` | Most capable |
| `codestral-latest` | Optimized for code |

---

## Detailed Usage

### Step-by-Step Workflow

The streaming chat completion workflow follows six steps:

1. **Install SDK & Configure Auth** — Install `mistralai` and set `MISTRAL_API_KEY`
2. **Initialize Client** — Create a `Mistral` client instance with your API key
3. **Construct Messages** — Build the message payload with system/user/assistant messages
4. **Open Stream** — Call `client.chat.stream()` to open an SSE connection
5. **Consume Chunks** — Iterate over chunks; each contains `chunk.data.choices[0].delta.content`
6. **Finalize** — The stream closes automatically when generation completes

### Sync Streaming

```bash
python scripts/stream_chat.py "Your prompt here"
python scripts/stream_chat.py --config config/default.yaml --model mistral-small-latest "Hello"
```

### Async Streaming

```bash
python scripts/stream_chat_async.py "Your prompt here"
```

### Interactive Chatbot

```bash
python scripts/interactive_chatbot.py
python scripts/interactive_chatbot.py --model mistral-small-latest --temperature 0.3
python scripts/interactive_chatbot.py --system "You are a pirate. Respond in pirate speak."
```

**Chatbot commands:**

| Command | Description |
|---------|-------------|
| `/new` | Start a new conversation |
| `/model NAME` | Switch model |
| `/system MSG` | Set system message (resets conversation) |
| `/temp VALUE` | Set temperature (0.0 - 1.0) |
| `/config` | Show current settings |
| `/help` | Show help |
| `/quit` | Exit |

### Using as a Library

```python
from src.client.factory import create_client
from src.messages.builder import build_messages
from src.streaming.chat import stream_chat
from src.streaming.handlers import print_stream_handler

client = create_client()
messages = build_messages("What is streaming?", system_message="Be concise.")

response = stream_chat(
    client=client,
    model="mistral-large-latest",
    messages=messages,
    temperature=0.5,
    on_token=print_stream_handler,
)
```

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `MISTRAL_API_KEY` | Your Mistral AI API key | Yes (unless passed via `--api-key`) |

---

## References

- [Mistral AI Python Client](https://github.com/mistralai/client-python) — Official SDK
- [Mistral AI Documentation](https://docs.mistral.ai) — API reference and guides
- [Mistral AI Console](https://console.mistral.ai/) — API key management

---

## License

This project is provided as a reference implementation. See the [Mistral AI Terms of Service](https://mistral.ai/terms/) for API usage terms.
