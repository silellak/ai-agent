import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    if not os.path.isdir(working_directory + "/" +directory):
        return f'Error: "{directory}" is not a directory'

    working_directory_path = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_directory_path, directory))
    # Will be True or False
    valid_target_dir = os.path.commonpath([working_directory_path, target_dir]) == working_directory_path
    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if (directory == "."):
        return_string = "Result for current directory:\n"
    else:
        return_string = f"Result for {directory}:\n"

    for item in os.listdir(target_dir):
        try:
            file_name = os.path.basename(target_dir + "/" + item)
            file_size = os.path.getsize(target_dir + "/" + item)
            is_directory = os.path.isdir(target_dir + "/" + item)

            return_string += f" - {file_name}: file_size={file_size} bytes, is_dir={is_directory}\n"
        except Exception as e:
            return f"Error: {e}"

    return return_string.strip()

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)