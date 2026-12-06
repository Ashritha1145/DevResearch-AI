from app.services.github_service import (
    get_repository_info,
    get_repository_tree,
    get_readme,
    get_file_content
)

REPO_URL = "https://github.com/octocat/Hello-World"


def main():
    print("\n--- REPOSITORY INFO ---")
    print(get_repository_info(REPO_URL))

    print("\n--- FILE TREE ---")
    print(get_repository_tree(REPO_URL))

    print("\n--- README ---")
    print(get_readme(REPO_URL))

    print("\n--- INDIVIDUAL FILE ---")
    print(get_file_content(REPO_URL, "README"))


if __name__ == "__main__":
    main()