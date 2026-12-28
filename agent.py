import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

SERVER_FILE = Path(__file__).parent / "mcp_server.py"

SERVER_CONFIG = {
    "mcpServers": {
        "courses": {
            "command": sys.executable,
            "args": [str(SERVER_FILE), "stdio"],
        }
    }
}

SYSTEM_PROMPT = (
    "You are a helpful course management assistant "
    "Use the available tools to answer questions and manage the user's courses, assignments, and notes "
    "IMPORTANT: never add a course that already exists and never add an assignment to a course that does not exist "
    "Always check the existing courses first using get_courses before adding a course or an assignment "
    "When a date has no year always call get_today first and choose the year so that the date is in the future, never in the past"
)

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GOOGLE_API_KEY"),
)


async def main():
    async with MCPAdapter(SERVER_CONFIG) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(
            model=model,
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
        )

        messages = []
        print("Course assistant is ready. Type 'exit' to quit.")

        while True:
            user_input = input("\nYOU: ").strip()
            if user_input.lower() == "exit":
                break
            if not user_input:
                continue

            messages.append({"role": "user", "content": user_input})
            print(f"Messages sent to agent: {len(messages)}")

            result = await agent.ainvoke({"messages": messages})

            called_tools = []
            for msg in result["messages"][len(messages):]:
                if getattr(msg, "tool_calls", None):
                    for tc in msg.tool_calls:
                        called_tools.append(f"{tc['name']}({tc['args']})")
            print(f"Tools called: {called_tools}")

            messages = result["messages"]
            print(f"\nLLM:\n{messages[-1].text}")


if __name__ == "__main__":
    asyncio.run(main())