import os
import argparse
import call_function
from prompts import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from call_function import available_functions

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise ValueError("GEMINI_API_KEY is not set in the environment variables.")

client = genai.Client(api_key=api_key)
final_response = False

for _ in range(20):
    response = client.models.generate_content(model="gemini-2.5-flash", 
                                contents=messages,
                                config=types.GenerateContentConfig(
                                    tools=[available_functions],
                                    system_instruction=system_prompt, 
                                    temperature=0))

    if (response.candidates is not None and len(response.candidates) > 0):
        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)

    if response.usage_metadata is not None:
        if args.verbose:
            print("User prompt:", args.user_prompt)
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    else:
        raise RuntimeError("Response does not contain usage metadata.")

    if response.function_calls is not None and len(response.function_calls) > 0:
        function_result_list = []
        for function_call in response.function_calls:
            function_call_result = call_function.call_function(function_call, verbose=args.verbose)

            if (function_call_result.parts is None or len(function_call_result.parts) == 0):
                raise Exception("Function call response does not contain parts.")
            
            function_call_response = function_call_result.parts[0].function_response

            if (function_call_response is None):
                raise Exception("Function call response part does not contain text.")
            
            if (function_call_response.response is None):
                raise Exception("Function call response part does not contain a response.")
            
            function_result_list.append(function_call_result.parts[0])

            if (args.verbose):
                print(f"-> {function_call_result.parts[0].function_response.response}")

        messages.append(types.Content(role="user", parts=function_result_list))
    else:
        print(response.text)
        final_response = True
        break

if not final_response:
    print("Maximum number of iterations reached without a final response.")
    exit(1)