import os
from google import genai
from google.genai import types
from config import MAX_CHARS

def get_file_content(working_directory, file_path):
    abs_root = os.path.abspath(working_directory)
    abs_target = os.path.abspath(os.path.join(working_directory, file_path))
    inside = abs_target == abs_root or abs_target.startswith(abs_root + os.sep)
    if not inside:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(abs_target):
        return f'Error: File not found or is not a regular file: "{file_path}"' 
    try:
        with open(abs_target, "r") as f:
            content = f.read(MAX_CHARS + 1)
    except Exception as e:
        return f"Error: {e}"

    if len(content) > MAX_CHARS:
        content = content[:MAX_CHARS] + f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

    return content 

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read file contents.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file whose contents should be read",
            ),
        },
    ),
)