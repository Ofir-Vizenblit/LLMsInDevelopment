import asyncio
import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

SERVER_URL = "http://localhost:8001/mcp"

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


async def run_prompt(agent, prompt_text: str) -> str:
    print("\n" + "=" * 60)
    print(f"USER: {prompt_text}")

    result = await agent.ainvoke({"messages": [{"role": "user", "content": prompt_text}]})

    called_tools = []
    for msg in result["messages"]:
        if getattr(msg, "tool_calls", None):
            for tc in msg.tool_calls:
                called_tools.append(f"{tc['name']}({tc['args']})")

    print("Tools called (in order):")
    if called_tools:
        for i, tool_call in enumerate(called_tools, 1):
            print(f"  {i}. {tool_call}")
    else:
        print("  None")

    answer = result["messages"][-1].text
    print(f"\nLLM:\n{answer}")
    return answer


async def main():
    test_prompts = [
        "What courses am I taking?",
        "Add the course Linear Algebra, taught by Dr. Levi, 2 credits",
        "To the course Linear Algebra add assignment 'Homework 1' due 15.1, weight 10",
        "Add the course Linear Algebra again",
        "To the course Operating Systems add assignment 'Exercise 1' due 20.1, weight 5",
        "What do I need to submit in the next month?",
    ]

    async with MCPAdapter(SERVER_URL) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(
            model=model,
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
        )

        for prompt in test_prompts:
            await run_prompt(agent, prompt)


if __name__ == "__main__":
    asyncio.run(main())