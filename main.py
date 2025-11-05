import os, sys, json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from dotenv import load_dotenv
from google import genai
from google.genai import types  
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python import schema_run_python_file
from functions.write_file_content import schema_write_file
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python import run_python_file
from functions.write_file_content import write_file
from call_function import call_function 

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content, 
        schema_run_python_file,
        schema_write_file
    ]
)

TOOL_REGISTRY = {
    "get_files_info": get_files_info, 
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file
}

def dispatch_tool(name: str, args: dict | None = None) -> str:
    if name not in TOOL_REGISTRY:
        return json.dumps({"error": f"unknown tool: {name}"})
    args = args or {}
    try: 
        if isinstance(args, dict):
            return TOOL_REGISTRY[name](**args)
        else:
            return TOOL_REGISTRY[name]() #or handle non-dict as needed
    except Exception as e:
        return json.dumps({"error": str(e)})

    #defaults 
    if name == "get_files_info": 
        args.setdefault("working_directory", ".")

    if name == "get_file_content":
        args.setdefault("working_directory", ".")
        if "file_path" not in args:
            return json.dumps({"error": "file_path is required"})
    
    if name == "run_python_file":
        args.setdefault("file_path", "calculator/main.py")

    if name == "write_file":
        if "file_path" not in args or "content" not in args:
            return json.dumps({"error": "file_path and content are required"})

    try:
        result = TOOL_REGISTRY[name](**args)
    except TypeError:
        #fallback if your tool expects a single dictionary
        result = TOOL_REGISTRY[name](args)
    #ensure it's serializable text
    try:
        return json.dumps(result)
    except Exception:
        return str(result)

def main():
    load_dotenv() 

    args = sys.argv[1:]
    verbose = '--verbose' in args
    clean_args = list(filter(lambda a: a != "--verbose", args))
    if not clean_args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here"')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)
    user_prompt = " ".join(clean_args)
    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

List files: call "get_files_info" with:
- path (optional)

Read file: call "get_file_content" with:
- file_path

Execute Python: call "run_python" with:
- file_path (e.g., "tests.py")
- args (list of strings, optional)

Write file: call "write_file_content" with:
- file_path
- content

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

When asked about the repository, first call get_files_info, then selectively call get_file_content, and so on. Always use tools rather than asking the user for file paths.
"""

    if verbose:
        print(f"User prompt: {user_prompt}")
    

    #print("API key loaded:",bool(api_key))
    #assert api_key, "Missing GEMINI_API_KEY"
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        sys.exit("Missing GEMINI_API_KEY")
    
    client = genai.Client(api_key=api_key)

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]
    for _ in range(20):
        response = client.models.generate_content(
            model = 'gemini-2.0-flash-001', 
            contents = messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], 
                system_instruction=system_prompt,
            ),
        )
        handled_tool = False

        for candidate in response.candidates:
            messages.append(candidate.content)
            
            for part in candidate.content.parts:
                if part.function_call is not None:
                    name = part.function_call.name
                    args = dict(part.function_call.args or {})
                    #per-tool logging(useful)
                    print(f" - Calling function: {name}")

                #dispatch: call your local function by name with args
                    result_text = dispatch_tool(name, args)
                    messages.append(types.Content(role="user", parts=[types.Part(text=result_text)]))
                    handled_tool = True    

        if handled_tool:
            #Let the next iteration run with updated messages
            continue

        if response.text:
            print("Final response:")
            print(response.text)
            break  

    if response.function_calls: 
        for function_call_part in response.function_calls:
            if function_call_part.name == "run_python":
                args = dict(function_call_part.args or {})
                if "file_path" not in args and "tests.py" in user_prompt.lower():
                    args["file_path"] = "tests.py"
                else:
                    #default to tests.py if user said "run tests.py"
                    #or leave as-is if not obvious
                    pass
                    function_call_part.args = args  # update before dispatch
            function_call_result = call_function(function_call_part, verbose=verbose)
            #Validate and print result if verbose
            try:
                resp = function_call_result.parts[0].function_response.response
            except Exception:
                raise RuntimeError("Function call returned no function_response.response")
            if verbose:
                print(f"-> {resp}")
    else:
        print(response.text)
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")



if __name__ == "__main__":
    main()
