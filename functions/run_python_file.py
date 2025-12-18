import os
import subprocess
from google.genai import types


def run_python_file(working_directory, file_path, args=[]):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file = os.path.normpath(os.path.join(abs_working_dir, file_path))

        if os.path.commonpath([abs_working_dir, abs_file]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.exists(abs_file):
            return f'Error: File "{file_path}" not found.'
        
        if not abs_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'
        
        output = subprocess.run(
            args=["python", abs_file] + args, 
            text=True,
            capture_output=True, 
            timeout=30,
            cwd=abs_working_dir
            )
        
        msg = ""
        if output.stdout:
            msg += f"STDOUT: {output.stdout}"
        if output.stderr:
            if msg:
                msg += "\n"
            msg += f"STDERR: {output.stderr}"
        if output.returncode != 0:
            if msg:
                msg += "\n"
            msg += f"Process exited with code {output.returncode}"

        if not msg:
            msg = "No output produced"
        return msg

    except Exception as e:
        return f"Error: executing Python file: {e}"  


schema_run_python_file_info = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a Python file within the working directory and return its output.",
    parameters={
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to the Python file to execute, relative to the working directory.",
            },
            "args": {
                "type": "array",
                "items": {
                    "type": "string",
                },
                "description": "Optional list of command-line arguments to pass to the Python script.",
                "default": [],
            },
        },
    },
)