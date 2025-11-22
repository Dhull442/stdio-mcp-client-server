# MCP Chat

MCP Chat is a command-line interface application that enables interactive chat capabilities with AI models through the Openrouter API. The application supports document retrieval, command-based prompts, and extensible tool integrations via the MCP (Model Control Protocol) architecture.

## Prerequisites

- Python
- Openrouter API Key
- uv - optional

## Setup

### Configure the env

1. Create or edit the `.env` file in the project root and verify that the following variables are set correctly:

```
OPENROUTER_API_KEY=""  # Enter your Openrouter API secret key
```

### Running the project

```bash
uv run main.py
```

## Usage

### Basic Interaction

Simply type your message and press Enter to chat with the model.

### Document Retrieval

Use the @ symbol followed by a document ID to include document content in your query:

```
> Tell me about @deposition.md
```

### Commands

Use the / prefix to execute commands defined in the MCP server:

```
> /summarize deposition.md
```

Commands will auto-complete when you press Tab.
