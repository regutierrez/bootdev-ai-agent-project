import argparse
import os
from typing import cast

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import available_functions
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file
from prompts import system_prompt

_ = load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise Exception(RuntimeError)


def call_function(
    function_call: types.FunctionCall, verbose: bool = False
) -> types.Content:
    if verbose:
        print(f"Calling function: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")

    function_map = {
        "get_file_content": get_file_content,
        "write_file": write_file,
        "get_files_info": get_files_info,
        "run_python_file": run_python_file,
    }

    function_name = function_call.name or ""

    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    args = dict(function_call.args) if function_call.args else {}

    args["working_directory"] = "./calculator"

    function_result = function_map[function_name](**args)  # pyright: ignore[reportAny]

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="chat")
    _ = parser.add_argument("prompt", type=str)
    _ = parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    prompt = cast(str, args.prompt)
    verbose = cast(bool, args.verbose)

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]

    for _ in range(20):
        content = client.models.generate_content(  # pyright: ignore[reportUnknownMemberType]
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            ),
        )
        if verbose:
            print("User prompt: ", prompt)
            if content.usage_metadata:
                print("Prompt tokens: ", content.usage_metadata.prompt_token_count)
                print(
                    "Response tokens: ", content.usage_metadata.candidates_token_count
                )

        if content.function_calls:
            function_results: list[object] = []
            for f in content.function_calls:
                function_call_result = call_function(f, verbose=verbose)
                if not function_call_result.parts:
                    raise Exception(f"Error: Function call ({f}) not run.")

                if not function_call_result.parts[0].function_response:
                    raise Exception(f"Error: Empty function call ({f}) output.")

                result = function_call_result.parts[0].function_response.response

                if not result:
                    raise Exception(f"Error: Empty function call ({f}) output.")

                function_results.append(result)

                if verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )

        print("Response: ", content.text)


if __name__ == "__main__":
    main()
