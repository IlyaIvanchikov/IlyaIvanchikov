"""Reads every number the profile shows. All sources are public and need no secret.

GITHUB_TOKEN, when set, only lifts the REST API rate limit (60 requests/hour without it).
"""
import html
import json
import os
import re
import urllib.error
import urllib.request

userAgent = "github-profile-build (+https://github.com/IlyaIvanchikov/IlyaIvanchikov)"
requestTimeoutSeconds = 30


class SourceError(Exception):
    """One source could not be read or understood. build.py then falls back to the last saved copy."""


def download_text(url: str) -> str:
    headers = {"User-Agent": userAgent}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=requestTimeoutSeconds) as response:
            return response.read().decode("utf8")
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise SourceError(f"{url}: {error}") from error


# ------------------------------------------------------------------ GitHub REST
def fetch_github(user: str) -> dict:
    account = json.loads(download_text(f"https://api.github.com/users/{user}"))
    repos = json.loads(download_text(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner"))
    own_repos = [repo for repo in repos if not repo["fork"]]
    return {
        "createdAt": account["created_at"][:10],
        "publicRepos": account["public_repos"],
        "followers": account["followers"],
        "starsEarned": sum(repo["stargazers_count"] for repo in own_repos),
        "repos": {
            repo["name"]: {
                "description": repo["description"] or "",
                "stars": repo["stargazers_count"],
                "language": repo["language"],
                "pushedAt": repo["pushed_at"][:10],
                "url": repo["html_url"],
            }
            for repo in own_repos
        },
    }


# ------------------------------------------------------------------ Telegram channel
def fetch_telegram(channel: str, post_count: int, skip_line_pattern: str) -> dict:
    """Reads the public web preview t.me/s/<channel>: subscriber count and the newest posts."""
    page = download_text(f"https://t.me/s/{channel}")
    subscribers_match = re.search(r'tgme_header_counter">([\d\s.,KkMm]+) subscribers', page)
    if not subscribers_match:
        raise SourceError(f"t.me/s/{channel}: subscriber count not found")
    skip_line = re.compile(skip_line_pattern) if skip_line_pattern else None
    posts = []
    for block in re.split(r'(?=<div class="tgme_widget_message_wrap)', page)[1:]:
        post_id = re.search(r'data-post="[^"/]+/(\d+)"', block)
        posted_at = re.search(r'<time datetime="([^"]+)"', block)
        views = re.search(r'tgme_widget_message_views">([^<]+)<', block)
        body = re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>', block, re.S)
        if not (post_id and posted_at and body):
            continue
        body_text = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", body.group(1))))
        lines = [line.strip() for line in body_text.split("\n") if line.strip()]
        title_lines = [line for line in lines if not (skip_line and skip_line.search(line))]
        posts.append({
            "id": int(post_id.group(1)),
            "postedAt": posted_at.group(1)[:10],
            "views": views.group(1).strip() if views else "",
            "title": (title_lines or lines or [""])[0],
            "url": f"https://t.me/{channel}/{post_id.group(1)}",
        })
    if not posts:
        raise SourceError(f"t.me/s/{channel}: no posts found")
    newest_posts = sorted(posts, key=lambda post: post["id"], reverse=True)[:post_count]
    return {"subscribers": subscribers_match.group(1).strip(), "posts": newest_posts}
