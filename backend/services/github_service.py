
import base64
import requests
from urllib.parse import urlparse

API = "https://api.github.com"

ALLOWED_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx",
    ".java", ".cpp", ".c", ".h", ".go",
    ".rs", ".php", ".rb", ".html", ".css",
    ".json", ".yaml", ".yml", ".toml",
    ".md", ".txt", ".sql", ".sh"
}

IGNORED_PARTS = {
    "node_modules", "venv", ".venv", ".git",
    "__pycache__", "dist", "build", "vendor"
}


def parse_repo_url(url):
    parsed = urlparse(url.strip())

    if parsed.scheme != "https" or parsed.netloc.lower() != "github.com":
        raise ValueError("Invalid GitHub repository URL")

    parts = parsed.path.strip("/").split("/")

    if len(parts) != 2 or not all(parts):
        raise ValueError("Enter a valid repository URL")

    owner, repo = parts

    if repo.endswith(".git"):
        repo = repo[:-4]

    return owner, repo


def get_headers(token=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers


def github_get(url, token=None):
    response = requests.get(
        url,
        headers=get_headers(token),
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def fetch_repository(url, token=None):
    owner, repo = parse_repo_url(url)

    base = f"{API}/repos/{owner}/{repo}"

    metadata = github_get(base, token)

    branch = metadata["default_branch"]

    commit = github_get(
        f"{base}/commits/{branch}",
        token
    )

    tree_sha = commit["commit"]["tree"]["sha"]

    tree = github_get(
        f"{base}/git/trees/{tree_sha}?recursive=1",
        token
    )

    if tree.get("truncated"):
        raise ValueError("Repository is too large for this MVP")

    files = []

    for item in tree["tree"]:

        if item["type"] != "blob":
            continue

        path = item["path"]

        if any(
            part in IGNORED_PARTS
            for part in path.split("/")
        ):
            continue

        extension = (
            "." + path.rsplit(".", 1)[-1].lower()
            if "." in path.split("/")[-1]
            else ""
        )

        if extension not in ALLOWED_EXTENSIONS:
            continue

        if item.get("size", 0) > 100_000:
            continue

        blob = github_get(
            f"{base}/git/blobs/{item['sha']}",
            token
        )

        if blob.get("encoding") != "base64":
            continue

        try:
            content = base64.b64decode(
                blob["content"]
            ).decode("utf-8")
        except (UnicodeDecodeError, ValueError):
            continue

        files.append({
            "path": path,
            "content": content
        })

    return {
        "name": metadata["full_name"],
        "description": metadata.get("description"),
        "branch": branch,
        "commit_sha": commit["sha"],
        "files": files
    }
