"""
save.py

AITEE HUB Save Tool

Save reports, research findings, analyses, and structured
data to the project workspace.
"""

from pathlib import Path
from typing import Annotated
from datetime import datetime
import json

from langchain_core.tools import tool

@tool
def save_file(
    filename: Annotated[
        str,
        "Relative path of the file to save."
    ],
    content: Annotated[
        str,
        "Content to write to the file."
    ],
    append: Annotated[
        bool,
        "Append instead of overwrite."
    ] = False,
):
    """
    Save text or markdown to a file.
    """

    path = Path(filename)

    path.parent.mkdir(parents=True, exist_ok=True)

    mode = "a" if append else "w"

    with open(path, mode, encoding="utf-8") as f:

        if append:
            f.write(
                f"\n\n---\nSaved: {datetime.now()}\n\n"
            )

        f.write(content)
    
    return {
        "status": "success",
        "path": str(path),
        "saved_at": datetime.now().isoformat(),
    }


def save_json(
    filename: Annotated[
        str,
        "JSON file path."
    ],
    data,
):
    """
    Save structured JSON data.
    """

    path = Path(filename)

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:

        json.dump(
            data,
            f,
            indent=2,
            ensure_ascii=False,
        )

    return {
        "status": "success",
        "path": str(path),
    }


def append_markdown(
    filename: Annotated[
        str,
        "Markdown file."
    ],
    heading: Annotated[
        str,
        "Heading for the new section."
    ],
    content: Annotated[
        str,
        "Markdown content."
    ],
):
    """
    Append a markdown section.
    """

    path = Path(filename)

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "a", encoding="utf-8") as f:

        f.write(f"\n\n# {heading}\n\n")

        f.write(content)

    return {
        "status": "success",
        "path": str(path),
    }