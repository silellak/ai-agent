import os
import subprocess
from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    try: 
        working_directory_path = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_directory_path, file_path))
        # Will be True or False
        valid_target_dir = os.path.commonpath([working_directory_path, target_dir]) == working_directory_path
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        full_path = os.path.normpath(os.path.join(working_directory, file_path))
        if not os.path.isfile(full_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", os.path.abspath(full_path)] 

        if args:
            command.extend(args)

        completedProcess = subprocess.run(command, cwd=working_directory, timeout=30, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        output_string = ""

        if completedProcess.returncode != 0:
            output_string += f'Process exited with code {completedProcess.returncode}'
        
        if (completedProcess.stdout.strip() == "" and completedProcess.stderr.strip() == ""):
            output_string += completedProcess.stdout.strip()
        elif (completedProcess.stdout.strip() != ""):
            output_string += 'STDOUT: ' + completedProcess.stdout.strip()
        elif (completedProcess.stderr.strip() != ""):
            output_string += 'STDERR: ' + completedProcess.stderr.strip()

        return output_string.strip()
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file relative to the working directory",
    parameters=types.Schema(
        required=["file_path"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of string arguments to pass to the Python file when executing",
            ),
        },
    ),
)