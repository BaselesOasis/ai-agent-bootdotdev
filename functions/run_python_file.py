import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="EXECUTOR: Runs a python file IMMEDIATELY. Use this directly when the user asks to 'run' or 'execute' a file, even if you haven't listed the directory yet.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="path to python file, wich will be run",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="args for the executed project",
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=None):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
    valid_file_path = (
        os.path.commonpath([abs_file_path, abs_working_dir]) == abs_working_dir
    )
    if not valid_file_path:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(abs_file_path):
        return f'Error: "{file_path}" does not exist or is not a regular file'

    if not abs_file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'

    try:
        command = ["python", abs_file_path]
        if args is not None:
            command.extend(*args)

        output = subprocess.run(
            command, text=True, timeout=30, cwd=abs_working_dir, capture_output=True
        )
        if output.returncode != 0:
            return f"Process exited with code {output.returncode}"
        if output.stdout is None and output.stderr is None:
            return "No output produced"
        else:
            return f"STDOUT: {output.stdout} \nSTDERR: {output.stderr}"
    except Exception as e:
        return f"Error: executing Python file: {e}"
