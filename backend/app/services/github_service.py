import os
import re
import base64
from urllib.parse import quote

import requests


GITHUB_API = "https://api.github.com"

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"


def parse_github_url(repository_url: str):

    match = re.match(
        r"https?://github\.com/([^/]+)/([^/]+)/?$",
        repository_url.strip()
    )

    if not match:
        raise ValueError("Invalid GitHub repository URL")

    return match.group(1), match.group(2)


def get_repository_info(repository_url: str):

    owner, repo = parse_github_url(repository_url)

    response = requests.get(
        f"{GITHUB_API}/repos/{owner}/{repo}",
        headers=HEADERS,
        timeout=15
    )

    if response.status_code == 404:
        raise ValueError("Repository not found or is private")

    response.raise_for_status()

    data = response.json()

    return {
        "name": data["name"],
        "full_name": data["full_name"],
        "description": data.get("description"),
        "default_branch": data["default_branch"],
        "language": data.get("language"),
        "stars": data["stargazers_count"],
        "url": data["html_url"]
    }


def get_repository_tree(repository_url: str):

    owner, repo = parse_github_url(repository_url)

    info = get_repository_info(repository_url)
    branch = info["default_branch"]

    response = requests.get(
        f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{quote(branch, safe='')}",
        params={"recursive": "1"},
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    return {
        "repository": info["full_name"],
        "default_branch": branch,
        "total_files": len(data.get("tree", [])),
        "files": [
            {
                "path": item["path"],
                "type": item["type"],
                "size": item.get("size", 0)
            }
            for item in data.get("tree", [])
        ],
        "truncated": data.get("truncated", False)
    }


def get_readme(repository_url: str):

    owner, repo = parse_github_url(repository_url)

    response = requests.get(
        f"{GITHUB_API}/repos/{owner}/{repo}/readme",
        headers=HEADERS,
        timeout=15
    )

    if response.status_code == 404:
        return None

    response.raise_for_status()

    data = response.json()

    if data.get("encoding") != "base64":
        return data.get("content")

    return base64.b64decode(
        data["content"]
    ).decode("utf-8", errors="replace")


def get_file_content(
    repository_url: str,
    file_path: str,
    branch: str = None
):

    owner, repo = parse_github_url(repository_url)

    encoded_path = quote(file_path, safe="/")

    params = {"ref": branch} if branch else {}

    response = requests.get(
        f"{GITHUB_API}/repos/{owner}/{repo}/contents/{encoded_path}",
        params=params,
        headers=HEADERS,
        timeout=20
    )

    if response.status_code == 404:
        raise ValueError(f"File not found: {file_path}")

    response.raise_for_status()

    data = response.json()

    if data.get("type") != "file":
        raise ValueError("The requested path is not a regular file")

    if data.get("encoding") != "base64":
        raise ValueError("Unsupported file encoding")

    content = base64.b64decode(
        data["content"]
    ).decode("utf-8", errors="replace")

    return {
        "file_path": file_path,
        "content": content,
        "size": data.get("size", 0),
        "url": data.get("html_url")
    }


def get_github_rate_limit():

    response = requests.get(
        f"{GITHUB_API}/rate_limit",
        headers=HEADERS,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()["resources"]["core"]

    return {
        "authenticated": bool(GITHUB_TOKEN),
        "limit": data["limit"],
        "remaining": data["remaining"],
        "used": data["used"],
        "reset": data["reset"]
    }