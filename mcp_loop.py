import asyncio
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()

MODEL = "gemini-3.5-flash-lite"
SERVER_URL = "http://localhost:8001/mcp"

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


async def run(session: ClientSession, user_prompt: str) -> str:
    print(f"USER: {user_prompt}")


    mcp_tools = await session.list_tools()
    tools = types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name=t.name,
                description=t.description,
                parameters_json_schema=t.input_schema,
            )
            for t in mcp_tools.tools
        ]
    )

    config = types.GenerateContentConfig(
        tools=[tools],
        temperature=0,
    )

    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_prompt)],
        )
    ]

    llm_calls = 0

    while True:
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=config,
        )
        llm_calls += 1

        function_calls = response.function_calls or []

        if not function_calls:
            answer = response.text or ""
            print(f"\nANSWER:\n{answer}")
            return answer

        contents.append(response.candidates[0].content)

        tool_result_parts = []
        for fc in function_calls:
            args = dict(fc.args) if fc.args else {}
            print(f"\n-> calling {fc.name}({args})")

            result = await session.call_tool(fc.name, args)
            print(f"result.content: {result.content}")

            texts = [block.text for block in result.content]
            if texts:
                tool_text = "\n".join(texts)
            else:
                tool_text = "No results found"
            print(f"sent to LLM: {tool_text}")

            tool_result_parts.append(
                types.Part.from_function_response(
                    name=fc.name,
                    response={"result": tool_text},
                )
            )

        contents.append(types.Content(role="user", parts=tool_result_parts))

        if llm_calls >= 10:
            msg = "Stopped: too many rounds."
            print(msg)
            return msg


async def main():
    async with streamable_http_client(SERVER_URL) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            await run(session, "What courses am I taking?")
            await run(session, "What are the assignments in the course Data Structures?")


if __name__ == "__main__":
    asyncio.run(main())