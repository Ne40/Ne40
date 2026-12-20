#!/usr/bin/env python3
"""Refresh numbers inside assets/terminal.svg via GitHub public REST API.
No third-party dependencies or personal access token needed in GitHub Actions.
"""
import os
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

USER = "Ne40"
SVG = Path(__file__).resolve().parents[1] / "assets" / "terminal.svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def github(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Ne40-profile-readme"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = Request("https://api.github.com" + path, headers=headers)
    with urlopen(req, timeout=30) as res:
        return json.load(res)


def main():
    info = github("/users/" + USER)
    repos = []
    page = 1
    while True:
        chunk = github(f"/users/{USER}/repos?per_page=100&page={page}&type=owner")
        repos.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1
        if page > 20:
            raise RuntimeError("Unexpected pagination: more than 2,000 repos")
    stats = {
        "repos": info["public_repos"],
        "followers": info["followers"],
        "following": info["following"],
        "stars": sum(repo.get("stargazers_count", 0) for repo in repos),
    }
    content = SVG.read_text(encoding="utf-8")
    for key, value in stats.items():
        pattern = rf'(<text[^>]*\bid="stat_{key}"[^>]*>)[^<]*(</text>)'
        content, count = re.subn(pattern, lambda m: m.group(1) + str(value) + m.group(2), content)
        if count != 1:
            raise RuntimeError(f"Couldn't update stat_{key}: matches={count}")
    SVG.write_text(content, encoding="utf-8")
    print("Updated:", stats)

if __name__ == "__main__":
    main()
