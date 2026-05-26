"""
openai_client.py
────────────────
OpenAI API essentials for automation:
  - Chat completion
  - Structured JSON output
  - Function calling (tool use)
  - Vision (analyze images)
  - Streaming responses
  - Cost estimation

Usage:
    pip install openai python-dotenv
    # .env: OPENAI_API_KEY=sk-...
    python openai_client.py
"""

import os
import json
from pathlib import Path
from typing import Any
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

load_dotenv()
client = OpenAI()   # reads OPENAI_API_KEY from env automatically

DEFAULT_MODEL = "gpt-4o-mini"   # cheap + smart for most tasks


# ── 1. Basic chat ─────────────────────────────────────────────────────────────

def chat(prompt: str, system: str = None, model: str = DEFAULT_MODEL) -> str:
    """Simple one-shot chat completion."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.3,
    )
    return resp.choices[0].message.content


# ── 2. Structured output (Pydantic model) ────────────────────────────────────

class EmailInfo(BaseModel):
    sender_name: str
    intent: str           # "question" | "complaint" | "purchase" | "other"
    urgency: str          # "low" | "medium" | "high"
    summary: str
    suggested_reply: str
    requires_human: bool

def analyze_email(email_text: str) -> EmailInfo:
    """Extract structured info from an email using GPT."""
    resp = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an email classification assistant. Extract structured information from customer emails."},
            {"role": "user", "content": f"Analyze this email:\n\n{email_text}"},
        ],
        response_format=EmailInfo,
    )
    return resp.choices[0].message.parsed


# ── 3. Function calling (tool use) ────────────────────────────────────────────

def get_weather(city: str) -> dict:
    """Simulated weather function (replace with real API)."""
    return {"city": city, "temp_c": 28, "condition": "Sunny", "humidity": 70}

def search_database(query: str) -> dict:
    """Simulated DB search."""
    return {"results": [{"id": 1, "name": "Product A", "price": 99.9}]}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_database",
            "description": "Search product database",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
]

TOOL_FUNCTIONS = {"get_weather": get_weather, "search_database": search_database}

def agent_with_tools(user_message: str) -> str:
    """GPT agent that can call Python functions."""
    messages = [{"role": "user", "content": user_message}]

    while True:
        resp = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = resp.choices[0].message
        messages.append(msg)

        # If no tool call → final answer
        if not msg.tool_calls:
            return msg.content

        # Execute each tool call
        for tc in msg.tool_calls:
            func = TOOL_FUNCTIONS[tc.function.name]
            args = json.loads(tc.function.arguments)
            result = func(**args)

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result),
            })


# ── 4. Streaming ──────────────────────────────────────────────────────────────

def stream_response(prompt: str):
    """Stream a response token by token (good for long outputs)."""
    print("Streaming: ", end="", flush=True)
    with client.chat.completions.stream(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for chunk in stream:
            if chunk.choices[0].delta.content:
                print(chunk.choices[0].delta.content, end="", flush=True)
    print()


# ── Demo ──────────────────────────────────────────────────────────────────────

def main():
    print("🤖 OpenAI API Demo\n")

    # 1. Basic chat
    print("1. Basic chat:")
    answer = chat(
        "What are the top 3 benefits of automation in 1 sentence each?",
        system="Be concise. Use emojis.",
    )
    print(answer)

    # 2. Structured output
    print("\n2. Email analysis (structured output):")
    sample_email = """
    Hi, I ordered the laptop 2 weeks ago and it still hasn't arrived.
    The tracking shows it's been stuck in the same location for 5 days.
    I need this urgently for work. Please help ASAP. - John
    """
    info = analyze_email(sample_email)
    print(f"  Intent: {info.intent}")
    print(f"  Urgency: {info.urgency}")
    print(f"  Summary: {info.summary}")
    print(f"  Needs human: {info.requires_human}")

    # 3. Function calling
    print("\n3. Agent with tools:")
    answer = agent_with_tools("What's the weather in Ho Chi Minh City and what laptops do you have?")
    print(f"  {answer}")

    # 4. Streaming
    print("\n4. Streaming:")
    stream_response("Write a 2-sentence automation tip for Python developers.")


if __name__ == "__main__":
    main()
