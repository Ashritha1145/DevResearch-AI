
from collections import Counter
from pathlib import PurePosixPath

LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "React JSX",
    ".ts": "TypeScript",
    ".tsx": "React TypeScript",
    ".java": "Java",
    ".cpp": "C++",
    ".c": "C",
    ".html": "HTML",
    ".css": "CSS",
    ".json": "JSON",
    ".md": "Markdown",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP"
}

IMPORTANT_FILES = {
    "README.md", "README",
    "package.json",
    "requirements.txt",
    "pyproject.toml",
    "Dockerfile",
    "docker-compose.yml",
    ".gitignore",
    "vite.config.js",
    "tsconfig.json"
}


def analyze_repository_structure(file_tree: dict):

    files = [
        item for item in file_tree.get("files", [])
        if item.get("type") == "blob"
    ]

    extensions = Counter()
    languages = Counter()
    directories = set()
    important_files = []
    source_files = []

    for item in files:
        path = item["path"]
        file_path = PurePosixPath(path)
        filename = file_path.name
        extension = file_path.suffix.lower()

        if extension:
            extensions[extension] += 1

        language = LANGUAGE_MAP.get(extension)

        if language:
            languages[language] += 1
            source_files.append(path)

        if filename in IMPORTANT_FILES:
            important_files.append(path)

        if str(file_path.parent) != ".":
            directories.add(str(file_path.parent))

    return {
        "total_files": len(files),
        "total_directories": len(directories),
        "languages": dict(languages),
        "file_extensions": dict(extensions),
        "important_files": important_files,
        "source_files": source_files,
        "directories": sorted(directories)
    }
