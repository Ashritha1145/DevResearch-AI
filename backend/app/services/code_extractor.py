from app.services.github_service import get_file_content

SOURCE_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".java", ".c", ".cpp", ".h", ".hpp",
    ".go", ".rs", ".php", ".rb", ".cs",
    ".kt", ".swift", ".html", ".css", ".sql"
}

MAX_FILE_SIZE = 200_000


def extract_source_files(repository_url, file_tree, max_files=20):
    extracted = []
    skipped = []

    for item in file_tree["files"]:
        path = item["path"]

        if item["type"] != "blob":
            continue

        extension = "." + path.rsplit(".", 1)[-1].lower() if "." in path else ""

        if extension not in SOURCE_EXTENSIONS:
            continue

        if item.get("size", 0) > MAX_FILE_SIZE:
            skipped.append({"path": path, "reason": "File too large"})
            continue

        if len(extracted) >= max_files:
            skipped.append({"path": path, "reason": "File limit reached"})
            continue

        try:
            result = get_file_content(repository_url, path)
            extracted.append(result)
        except Exception as error:
            skipped.append({"path": path, "reason": str(error)})

    return {
        "total_extracted": len(extracted),
        "total_skipped": len(skipped),
        "files": extracted,
        "skipped": skipped
    }
