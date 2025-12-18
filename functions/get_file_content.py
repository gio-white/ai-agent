import os
from config import MAX_FILE_CHAR
from google.genai import types


def get_file_content(working_directory, file_path):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_dir, file_path))
        
        if os.path.commonpath([abs_working_dir, target_file]) != abs_working_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        with open(target_file, "r") as f:
            content = f.read(MAX_FILE_CHAR)
    
            if f.read(1):
                content += (
                    f'[...File "{file_path}" truncated at {MAX_FILE_CHAR} characters]'
                )
        return content
    
    except Exception as e:
        return f"Error: {e}"
    


schema_get_file_content_info = types.FunctionDeclaration(
    name="get_file_content",
    description="Read the contents of a file within the working directory, truncated if it exceeds the maximum allowed size.",
    parameters={
        "type": "object",
        "properties": {
                "file_path": {
                "type": "string",
                "description": "Path of the file to read, relative to the working directory.",
            },
        },
    },
)