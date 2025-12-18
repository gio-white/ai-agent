import argparse
import os

from prompts import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content_info
from functions.run_python_file import schema_run_python_file_info
from functions.write_file import schema_write_file_info
from functions.call_function import call_function

available_functions = types.Tool(
    function_declarations=[schema_get_files_info, schema_get_file_content_info, schema_run_python_file_info, schema_write_file_info],
)


def main():
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    for _ in range(20):
        try:
            res = generate_content(client, messages, args.verbose)
            if res is not None:
                print("Final response:")
                print(res)
                break 
        except Exception as e:
            error = types.Content(role="user", parts=[types.Part(text=str(e))])
            messages.append(error)

def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[available_functions]
            ),
    )
    if not response.usage_metadata:
        raise RuntimeError("Gemini API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if not response.function_calls and response.text:
        print("Response:")
        print(response.text)
        return response.text

    results = []
    for function_call_part in response.function_calls:
        print(f" - Calling function: {function_call_part.name}")

        function_call_result = call_function(function_call_part, verbose)
        if not function_call_result.parts[0].function_response.response:
            raise Exception("The function call didn't work")
        results.append(function_call_result.parts[0])

        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
    
    messages.append(types.Content(role="user", parts=results))
    return


if __name__ == "__main__":
    main()
