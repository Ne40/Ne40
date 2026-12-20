#!/usr/bin/env python3
"""Update public GitHub statistics in the local terminal.svg asset.
The GitHub workflow supplies GITHUB_TOKEN. No additional packages required.
"""
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

USER = "Ne40"
SVG = Path(__file__).resolve().parents[1] / "assets" / "terminal.svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def github(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Ne40-profile-readme"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    request = Request("https://api.github.com" + path, headers=headers)
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def main():
    user = github("/users/" + USER)
    repos = []
    page = 1
    while True:
        batch = github(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
        if page > 20:
            raise RuntimeError("Too many pages of repositories")

    values = {
        "repos": user["public_repos"],
        "followers": user["followers"],
        "following": user["following"],
        "stars": sum(repository.get("stargazers_count", 0) for repository in repos),
    }
    source = SVG.read_text(encoding="utf-8")
    for key, value in values.items():
        pattern = rf'(<text[^>]*\bid="stat_{key}"[^>]*>)[^<]*(</text>)'
        source, updated = re.subn(pattern, lambda m: m.group(1) + str(value) + m.group(2), source)
        if updated != 1:
            raise RuntimeError(f"Bad SVG: stat_{key} match count is {updated}")
    SVG.write_text(source, encoding="utf-8")
    print("Public statistics updated:", values)


if __name__ == "__main__":
    main()
