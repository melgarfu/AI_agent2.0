import os
from google import genai
from google.genai import types

def get_files_info(working_directory, directory="."):
    abs_root = os.path.abspath(working_directory)
    abs_target = os.path.abspath(os.path.join(working_directory, directory))
    inside = abs_target == abs_root or abs_target.startswith(abs_root + os.sep)
    if not inside:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(abs_target):
        return f'Error: "{directory}" is not a directory'
    
    try:
        lines = []
        file_contents = os.listdir(abs_target)
        for file in file_contents:
            file_info = os.path.join(abs_target, file)
            file_size = os.path.getsize(file_info)
            file_dir = os.path.isdir(file_info)
            formatted_line = f"- {file}: file_size={file_size} bytes, is_dir={file_dir}"
            lines.append(formatted_line)
        return "\n".join(lines)
    except Exception as e:
        import traceback
        return f"Error: {e}" 
    
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
 