import json
import os
from typing import Any


BASE_DIR = os.path.dirname(__file__)
FILES_DIR = os.path.join(BASE_DIR, "files")


def _get_file_path(filename: str) -> str:
    """
    Returns the absolute path of a file inside storage/files/
    """
    if not filename.endswith(".json"):
        filename += ".json"
    return os.path.join(FILES_DIR, filename)


def load_data(filename: str) -> Any:
    """
    Load JSON data from a file.
    - If file does not exist → return empty dict
    - If file is empty/corrupt → return empty dict
    """
    file_path = _get_file_path(filename)

    if not os.path.exists(file_path):
        return {}

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, ValueError):
        return {}


def save_data(filename: str, data: Any) -> None:
    """
    Save Python data as JSON into a file.
    Overwrites existing content safely.
    """
    file_path = _get_file_path(filename)

    os.makedirs(FILES_DIR, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
