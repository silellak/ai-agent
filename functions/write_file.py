import os
from google.genai import types

def write_file(working_directory, file_path, content):
    try:
        if os.path.isdir(working_directory + "/" +file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        working_directory_path = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_directory_path, file_path))
        # Will be True or False
        valid_target_dir = os.path.commonpath([working_directory_path, target_dir]) == working_directory_path
        if not valid_target_dir:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        os.makedirs(os.path.dirname(target_dir), exist_ok=True)
        with open(target_dir, 'w') as file:
            file.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {e}"
    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a specified file relative to the working directory",
    parameters=types.Schema(
        required=["file_path", "content"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write to the file",
            ),
        },
    ),
)