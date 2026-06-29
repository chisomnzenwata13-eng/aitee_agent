from pathlib import Path

from deepagents.backends.utils import create_file_data

def load_context():

    memory = []

    files = {}

    for md in Path("research_md").glob("*.md"):

        memory.append(str(md))

        files[str(md)] = create_file_data(str(md))

    for skill in Path("skills").glob("*.md"):

        files[f"skills/{skill.name}"] = create_file_data(str(skill))

    return memory, files