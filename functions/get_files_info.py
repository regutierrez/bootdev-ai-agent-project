import os

from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="List files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            )
        },
    ),
)


def get_files_info(
    working_directory: str, directory: str = "."
) -> dict[str, dict[str, int | bool]]:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )
        if not valid_target_dir:
            raise Exception(
                f'Cannot list "{directory}" as it is outside the permitted working directory'
            )

        if not os.path.isdir(target_dir):
            raise Exception(f'"{directory}" is not a directory')

        dir_contents_dict = {
            key: {
                "file_size": os.path.getsize(os.path.join(target_dir, key)),
                "isdir": os.path.isdir(os.path.join(target_dir, key)),
            }
            for key in os.listdir(target_dir)
        }

        if directory == ".":
            print("Result for current directory: ")
        else:
            print(f"Result for '{directory}' directory: ")

        for c in dir_contents_dict.keys():
            print(
                f"\t- {c}: file_size={dir_contents_dict[c]['file_size']}, is_dir={dir_contents_dict[c]['isdir']}"
            )

        return dir_contents_dict

    except Exception as e:
        raise Exception(f"Error: {e}")
