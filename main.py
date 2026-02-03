import argparse
import os
from typing import Callable, cast
import sys
from config import MAX_ITERS

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    _ = parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    _ = parser.add_argument(
        "--verbose", action="store_true", help="Enable verbose output"
    )
    args = parser.parse_args()
    user_prompt = cast(str, args.user_prompt)
    verbose = cast(bool, args.verbose)

    _ = load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]
    if verbose:
        print(f"User prompt: {user_prompt}\n")

    for _ in range(MAX_ITERS):
        try:
            final_response = generate_content(client, messages, verbose)
            if final_response:
                print("Final response:")
                print(final_response)
                return
        except Exception as e:
            raise Exception(f"Error generating content: {e}")

    print(f"Max iterations ({MAX_ITERS}) reached")
    sys.exit(1)


def generate_content(
    client: genai.Client, messages: list[types.Content], verbose: bool
) -> str | None:
    generate_content_fn = cast(
        Callable[..., types.GenerateContentResponse],
        getattr(client.models, "generate_content"),
    )
    response = generate_content_fn(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    if response.candidates:
        for r in response.candidates:
            if not r.content:
                continue
            messages.append(r.content)

    if not response.usage_metadata:
        raise RuntimeError("Gemini API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    if not response.function_calls:
        return response.text

    function_responses: list[types.Part] = []
    for function_call in response.function_calls:
        result = call_function(function_call, verbose)
        if (
            not result.parts
            or not result.parts[0].function_response
            or not result.parts[0].function_response.response
        ):
            raise RuntimeError(f"Empty function response for {function_call.name}")
        if verbose:
            print(f"-> {result.parts[0].function_response.response}")
        function_responses.append(result.parts[0])

    messages.append((types.Content(role="user", parts=function_responses)))


if __name__ == "__main__":
    main()
