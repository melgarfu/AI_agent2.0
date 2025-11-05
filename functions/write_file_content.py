import os 
from google import genai
from google.genai import types

def write_file(working_directory=".", file_path=None, content=""):
    abs_root = os.path.abspath(working_directory)
    abs_target = os.path.abspath(os.path.join(working_directory, file_path))
    inside = abs_target == abs_root or abs_target.startswith(abs_root + os.sep)
    
    try:
    
        if not inside:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        parent = os.path.dirname(abs_target) 
        os.makedirs(parent, exist_ok=True)
        with open(abs_target, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        import traceback
        return f"Error: {e}" 

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write or overwrite files",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Write or overwrite files"
                ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Write or overwrite content"
            ),
        },
    ),
)