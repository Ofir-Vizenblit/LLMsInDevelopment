import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from tools import (
    get_today,
    get_courses,
    get_assignments,
    get_upcoming_deadlines,
    add_course,
    add_assignment,
    add_note,
)

load_dotenv()

tools = [
    get_today,
    get_courses,
    get_assignments,
    get_upcoming_deadlines,
    add_course,
    add_assignment,
    add_note,
]

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GOOGLE_API_KEY"),
)

agent = create_agent(
    model=model,
    tools=tools,
    system_prompt=(
        "You are a helpful course management assistant "
        "Use the available tools to answer questions and manage the user's courses, assignments, and notes "
        "IMPORTANT: never add a course that already exists and never add an assignment to a course that does not exist "
        "Always check the existing courses first using get_courses before adding a course or an assignment"
        "When a date has no year always call get_today first to find the correct year"
    ),)


def run_prompt(prompt_text: str) -> str:
    print(f"USER: {prompt_text}")

    result = agent.invoke({"messages": [{"role": "user", "content": prompt_text}]})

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


    answer = result["messages"][-1].content
    print(f"\nLLM:\n{answer}")
    return answer


if __name__ == "__main__":
    test_prompts = [
        "What are the assignments in the course AI-Driven Programming?" ,
        "And when is the first one due?",
    ]

    for prompt in test_prompts:
        run_prompt(prompt)