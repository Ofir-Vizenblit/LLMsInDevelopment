import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import get_today, get_courses, get_assignments

load_dotenv()

MODEL = "gemini-3.5-flash-lite"

tools = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="get_today",
            description="Returns today's date in YYYY-MM-DD format. "
                        "Use it whenever a date is relative or missing a year.",
            parameters=types.Schema(
                type="OBJECT",
                properties={},
            ),
        ),
        types.FunctionDeclaration(
            name="get_courses",
            description="Returns the list of all courses (name, lecturer, credits). "
                        "Use it when the user asks which courses they take, "
                        "and before any action on a course to get its exact name.",
            parameters=types.Schema(
                type="OBJECT",
                properties={},
            ),
        ),
        types.FunctionDeclaration(
            name="get_assignments",
            description="Returns all assignments (title, due date, weight) of one course. "
                        "Use it when the user asks about assignments of a specific course.",
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "course_name": types.Schema(
                        type="STRING",
                        description="The exact course name as returned by get_courses",
                    )
                },
                required=["course_name"],
            ),
        ),
    ]
)

tool_impls = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments,
}

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


def run(user_prompt: str) -> str:
    print("\n" + "=" * 60)
    print(f"USER: {user_prompt}")
    print("=" * 60)

    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_prompt)],
        )
    ]

    llm_calls = 0
    total_input_tokens = 0
    tools_called = []

    config = types.GenerateContentConfig(
        tools=[tools],
        temperature=0,
    )

    while True:
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=config,
        )
        llm_calls += 1

        if response.usage_metadata and response.usage_metadata.prompt_token_count:
            total_input_tokens += response.usage_metadata.prompt_token_count

        finish_reason = response.candidates[0].finish_reason if response.candidates else None
        function_calls = response.function_calls or []
        requested = [fc.name for fc in function_calls]
        print(
            f"\nRound {llm_calls}: stop_reason={finish_reason} | "
            f"tools requested={requested} | "
            f"input_tokens={response.usage_metadata.prompt_token_count if response.usage_metadata else 0}"
        )

        if not function_calls:
            answer = response.text or ""
            print(f"\nANSWER:\n{answer}")
            print("\n--- SUMMARY ---")
            print(f"LLM calls: {llm_calls}")
            print(f"Tools called: {tools_called}")
            print(f"Total input tokens: {total_input_tokens}")
            return answer

        contents.append(response.candidates[0].content)

        tool_result_parts = []
        for fc in function_calls:
            args = dict(fc.args) if fc.args else {}
            print(f"  -> calling {fc.name}({args})")

            result = tool_impls[fc.name](**args)
            tools_called.append(fc.name)

            tool_result_parts.append(
                types.Part.from_function_response(
                    name=fc.name,
                    response={"result": str(result)},
                )
            )

        contents.append(types.Content(role="user", parts=tool_result_parts))

        if llm_calls >= 10:
            msg = "Stopped: too many rounds."
            print(msg)
            return msg


if __name__ == "__main__":
    run("What courses am I taking?")
    run("How many assignments do I have in total across all my courses?")