import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt


def main():
    # parsing and creating promt
    parser = argparse.ArgumentParser(description="AI-Agent")
    parser.add_argument("user_prompt", type=str, help="enter user prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        response = generate_content(
            model="gemini-2.5-flash-lite",
            contents=messages,
        )

        if response.candidates is not None:
            content = response.candidates[0].content
            if content:
                messages.append(content)

        if response.function_calls:
            function_response_parts = []
            for function_call in response.function_calls:
                function_call_result = call_function(
                    function_call=function_call, verbose=args.verbose
                )

                if function_call_result.parts is None:
                    raise Exception("function_call_result.parts is empty")

                if function_call_result.parts[
                    0
                ].function_response is None or not isinstance(
                    function_call_result.parts[0].function_response,
                    types.FunctionResponse,
                ):
                    raise Exception(
                        "function_call_result is empty or function call did not properly return result as FunctionResponse obj."
                    )

                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("respons field is empty")

                function_response_parts.append(function_call_result.parts[0])

                if args.verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )

            messages.append(
                types.Content(
                    role="tool",
                    parts=function_response_parts,
                )
            )

        else:
            if args.verbose:
                print(f"User prompt: {args.user_prompt}")
                if response.usage_metadata:
                    print(
                        f"Prompt tokens: {response.usage_metadata.prompt_token_count}"
                    )
                    print(
                        f"Response tokens: {response.usage_metadata.candidates_token_count}"
                    )
            print("Response: ")
            print(response.text)
            return

    print("to many agent ittererations, forced stop.")


# generate_content
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("api_key was not able to load")
client = genai.Client(api_key=api_key)


def generate_content(model, contents):
    return client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[available_functions],
        ),
    )


if __name__ == "__main__":
    main()
