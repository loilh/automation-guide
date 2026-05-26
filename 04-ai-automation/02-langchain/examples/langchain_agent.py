"""
langchain_agent.py
──────────────────
ReAct agent with custom tools using LangChain.

The agent reasons step-by-step, decides which tool to call,
executes it, observes the result, and repeats until done.

Usage:
    pip install langchain langchain-openai python-dotenv
    # .env: OPENAI_API_KEY=sk-...
    python langchain_agent.py
"""

import os
import json
import math
from datetime import datetime
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import tool
from langchain_core.prompts import PromptTemplate
from langchain.memory import ConversationBufferWindowMemory
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


# ── 1. Define Tools ────────────────────────────────────────────────────────────
# Tools are just Python functions decorated with @tool

@tool
def calculate(expression: str) -> str:
    """
    Evaluate a mathematical expression safely.
    Input: a Python math expression like '2 ** 10' or 'math.sqrt(144)'
    """
    try:
        # Only allow safe math operations
        allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
        allowed["__builtins__"] = {}
        result = eval(expression, allowed)  # noqa: S307
        return str(result)
    except Exception as e:
        return f"Error: {e}"


@tool
def get_current_time(timezone: str = "UTC") -> str:
    """
    Get the current date and time.
    Input: timezone name like 'UTC' or 'Asia/Ho_Chi_Minh' (optional)
    """
    now = datetime.utcnow()
    return f"Current UTC time: {now.strftime('%Y-%m-%d %H:%M:%S')}"


@tool
def search_knowledge_base(query: str) -> str:
    """
    Search the product knowledge base for information.
    Use this to answer questions about products, prices, and availability.
    Input: search query string
    """
    # Simulated knowledge base — replace with real vector store lookup
    kb = {
        "laptop": {"name": "ProBook X5", "price": 1299, "stock": 15, "specs": "Intel i7, 16GB RAM, 512GB SSD"},
        "phone": {"name": "SmartPhone Pro", "price": 799, "stock": 42, "specs": "6.7-inch OLED, 256GB, 5G"},
        "headphones": {"name": "AudioMax 500", "price": 249, "stock": 8, "specs": "ANC, 30hr battery, USB-C"},
    }

    query_lower = query.lower()
    results = []
    for key, product in kb.items():
        if key in query_lower or product["name"].lower() in query_lower:
            results.append(product)

    if results:
        return json.dumps(results, indent=2)
    return "No products found matching your query."


@tool
def send_notification(message: str, channel: str = "slack") -> str:
    """
    Send a notification message to a channel.
    Input: message (str), channel ('slack' | 'email' | 'sms')
    """
    # In production: call Slack API, SendGrid, Twilio, etc.
    print(f"\n📢 [{channel.upper()}] {message}")
    return f"Notification sent to {channel}: '{message[:50]}...'" if len(message) > 50 else f"Notification sent to {channel}"


TOOLS = [calculate, get_current_time, search_knowledge_base, send_notification]


# ── 2. ReAct Agent ────────────────────────────────────────────────────────────

# The ReAct prompt tells the agent how to think and act
REACT_TEMPLATE = """You are a helpful assistant with access to tools.
Use tools when you need to look up information or perform actions.
Always think step by step.

You have access to the following tools:
{tools}

Use this format:
Question: the input question you must answer
Thought: think about what to do
Action: the action to take (must be one of [{tool_names}])
Action Input: the input to the action
Observation: the result of the action
... (repeat Thought/Action/Observation as needed)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought: {agent_scratchpad}"""

react_prompt = PromptTemplate.from_template(REACT_TEMPLATE)

agent = create_react_agent(llm, TOOLS, react_prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=TOOLS,
    verbose=True,         # prints reasoning steps
    max_iterations=5,     # prevent infinite loops
    handle_parsing_errors=True,
)


def run_agent(question: str) -> str:
    """Run the ReAct agent on a question."""
    result = agent_executor.invoke({"input": question})
    return result["output"]


# ── 3. Conversational Agent with Memory ───────────────────────────────────────

from langchain.chains import ConversationChain  # noqa: E402

memory = ConversationBufferWindowMemory(
    k=5,        # keep last 5 exchanges
    return_messages=True,
)

conversation = ConversationChain(
    llm=ChatOpenAI(model="gpt-4o-mini", temperature=0.3),
    memory=memory,
    verbose=False,
)


def chat_with_memory(user_input: str) -> str:
    """Chat with the LLM while maintaining conversation history."""
    return conversation.predict(input=user_input)


# ── 4. Simple LCEL Chain ──────────────────────────────────────────────────────

from langchain_core.prompts import ChatPromptTemplate  # noqa: E402
from langchain_core.output_parsers import StrOutputParser  # noqa: E402

def summarize_text(text: str, language: str = "English") -> str:
    """Summarize text using a simple LCEL chain."""
    prompt = ChatPromptTemplate.from_template(
        "Summarize the following text in 2-3 sentences in {language}:\n\n{text}"
    )
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"text": text, "language": language})


# ── Demo ──────────────────────────────────────────────────────────────────────

def main():
    print("🦜 LangChain Agent Demo\n")

    # 1. ReAct agent with tools
    print("=" * 50)
    print("1. ReAct Agent:")
    answer = run_agent(
        "What's the price of the laptop? Also, what is 1299 * 0.9 (10% discount)? "
        "Then send a Slack notification with the discounted price."
    )
    print(f"\n✅ Final Answer: {answer}\n")

    # 2. Conversational memory
    print("=" * 50)
    print("2. Conversation with Memory:")
    exchanges = [
        "My name is Loi and I'm building an automation system.",
        "What was my name again, and what am I building?",
        "Suggest 3 Python libraries I should learn for this.",
    ]
    for msg in exchanges:
        print(f"  You: {msg}")
        response = chat_with_memory(msg)
        print(f"  AI: {response}\n")

    # 3. Simple chain
    print("=" * 50)
    print("3. LCEL Summarization Chain:")
    long_text = """
    LangChain is a framework for developing applications powered by language models.
    It provides a standard interface for chains, integrations with other tools,
    and end-to-end chains for common applications. The framework enables building
    context-aware reasoning applications by connecting language models to other
    sources of data and allowing them to interact with their environment.
    """
    summary = summarize_text(long_text, "Vietnamese")
    print(f"  Summary (Vietnamese): {summary}")


if __name__ == "__main__":
    main()
