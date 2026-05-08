import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrites the content of a given file with the given content",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="path to file, of wich content will be replaced",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="content with wich to fill the given file.",
            ),
        },
    ),
)


def write_file(working_directory, file_path, content):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
    valid_file_path = (
        os.path.commonpath([abs_file_path, abs_working_dir]) == abs_working_dir
    )
    if not valid_file_path:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if os.path.isdir(abs_file_path):
        return f'Error: Cannot write to "{file_path}" as it is a directory'

    try:
        os.makedirs(os.path.dirname(abs_file_path), exist_ok=True)
        with open(abs_file_path, "w") as f:
            f.write(content)
        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )
    except Exception as e:
        return f"Error: {e}"
