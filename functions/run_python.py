import os
import subprocess
from google import genai
from google.genai import types


def run_python_file(working_directory, file_path, args=[]):
    abs_root = os.path.abspath(working_directory)
    abs_target = os.path.abspath(os.path.join(working_directory, file_path))
    inside = abs_target.startswith(abs_root + os.sep)
    
    
    
    if not inside:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(abs_target):
        return f'Error: File "{file_path}" not found.' 
    if not abs_target.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    
    #for step 5
    try: 
        completed = subprocess.run(
        ["python", abs_target, *args], #your comand list
        capture_output=True, 
        text=True,
        cwd=abs_root,
        timeout=30,
        )
        out = completed.stdout or ""
        err = completed.stderr or ""
        
        if not out and not err:
            return "No output produced" 
        result = f"STDOUT: {out}\nSTDERR: {err}"
        if completed.returncode != 0:
            result += f"\nProcess exited with code{completed.returncode}"
        return result
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute Python files with optional arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Execute Python files with optional arguments."),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Execute Python files with optional arguments."
            )
        },
    ),
)