#!/usr/bin/env python3
"""
Auto Release Notes Generator
-----------------------------
Pulls merged PRs from a GitHub repo between two tags (or since a date),
filters out internal noise, and uses the Anthropic API to draft
categorized, human-readable release notes.

Usage:
    python generate_release_notes.py --repo owner/name --from-tag v1.2.0 --to-tag v1.3.0
    python generate_release_notes.py --repo owner/name --since-days 14
    python generate_release_notes.py --repo owner/name --auto   # picks last two tags automatically

Environment variables:
    GITHUB_TOKEN      (optional but recommended, avoids low rate limits)
    ANTHROPIC_API_KEY (required to actually generate notes; without it,
                       the script still fetches + filters PRs and prints
                       the exact prompt it would have sent)

Author: Abu Ansari — portfolio project
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from typing import Optional

import requests

GITHUB_API = "https://api.github.com"

# Labels that signal a PR is not worth surfacing to end users / release notes.
NOISE_LABELS = {
    "chore", "internal", "test-only", "ci", "dependencies",
    "documentation-internal", "no-changelog", "skip-changelog",
}


def gh_headers() -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "release-notes-generator-portfolio-project",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def get_tag_date(repo: str, tag: str) -> Optional[datetime]:
    """Resolve a tag to the commit date it points at."""
    url = f"{GITHUB_API}/repos/{repo}/git/refs/tags/{tag}"
    r = requests.get(url, headers=gh_headers())
    if r.status_code != 200:
        return None
    ref = r.json()
    sha = ref["object"]["sha"]

    # Tags can point at a "tag" object or directly at a commit.
    obj_type = ref["object"]["type"]
    if obj_type == "tag":
        tag_obj = requests.get(f"{GITHUB_API}/repos/{repo}/git/tags/{sha}", headers=gh_headers()).json()
        sha = tag_obj["object"]["sha"]

    commit = requests.get(f"{GITHUB_API}/repos/{repo}/commits/{sha}", headers=gh_headers()).json()
    date_str = commit["commit"]["committer"]["date"]
    return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%SZ")


def list_recent_tags(repo: str, limit: int = 5):
    url = f"{GITHUB_API}/repos/{repo}/tags"
    r = requests.get(url, headers=gh_headers(), params={"per_page": limit})
    r.raise_for_status()
    return [t["name"] for t in r.json()]


def fetch_merged_prs(repo: str, since: datetime, until: Optional[datetime] = None):
    """Use the GitHub Search API to find merged PRs in a date window."""
    until = until or datetime.utcnow()
    query = (
        f"repo:{repo} is:pr is:merged "
        f"merged:{since.strftime('%Y-%m-%d')}..{until.strftime('%Y-%m-%d')}"
    )
    prs = []
    page = 1
    while True:
        r = requests.get(
            f"{GITHUB_API}/search/issues",
            headers=gh_headers(),
            params={"q": query, "per_page": 100, "page": page},
        )
        r.raise_for_status()
        data = r.json()
        items = data.get("items", [])
        prs.extend(items)
        if len(items) < 100:
            break
        page += 1
        if page > 5:  # safety cap
            break
    return prs


def filter_noise(prs: list) -> list:
    filtered = []
    for pr in prs:
        labels = {l["name"].lower() for l in pr.get("labels", [])}
        if labels & NOISE_LABELS:
            continue
        filtered.append(pr)
    return filtered


def build_prompt(repo: str, prs: list) -> str:
    pr_lines = []
    for pr in prs:
        title = pr["title"]
        number = pr["number"]
        labels = ", ".join(l["name"] for l in pr.get("labels", [])) or "none"
        body = (pr.get("body") or "").strip().replace("\n", " ")[:200]
        pr_lines.append(f"- #{number} \"{title}\" [labels: {labels}] — {body}")

    pr_block = "\n".join(pr_lines) if pr_lines else "(no qualifying PRs found)"

    prompt = f"""You are drafting release notes for the GitHub repository {repo}.

Below is a list of merged pull requests since the last release. Group them into:
1. Features
2. Fixes
3. Breaking Changes (only if clearly indicated)
4. Other Improvements

Rules:
- Write for an external/customer-facing audience: no internal jargon, no PR numbers in the prose.
- Each bullet should be one clear sentence describing the user-visible change.
- Skip anything that is purely internal tooling, CI, or refactors with no user impact.
- If a category has no items, omit it entirely.
- Output clean Markdown only, no preamble.

Pull requests:
{pr_block}
"""
    return prompt


def call_anthropic(prompt: str) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")

    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": "claude-sonnet-4-6",
            "max_tokens": 1500,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=60,
    )
    r.raise_for_status()
    data = r.json()
    return "".join(block.get("text", "") for block in data.get("content", []))


def main():
    parser = argparse.ArgumentParser(description="Generate release notes from merged GitHub PRs.")
    parser.add_argument("--repo", required=True, help="owner/name, e.g. octocat/hello-world")
    parser.add_argument("--from-tag", help="Start tag (exclusive)")
    parser.add_argument("--to-tag", help="End tag (inclusive), defaults to now")
    parser.add_argument("--since-days", type=int, help="Alternative: look back N days instead of tags")
    parser.add_argument("--auto", action="store_true", help="Auto-pick the last two tags")
    parser.add_argument("--output", default="RELEASE_NOTES.md", help="Output markdown file")
    parser.add_argument("--dry-run", action="store_true", help="Fetch + filter + show prompt, skip the LLM call")
    args = parser.parse_args()

    since = None
    until = None

    if args.auto:
        tags = list_recent_tags(args.repo, limit=2)
        if len(tags) < 2:
            print("Could not find two tags to compare.", file=sys.stderr)
            sys.exit(1)
        to_tag, from_tag = tags[0], tags[1]
        print(f"Auto-selected range: {from_tag} -> {to_tag}")
        since = get_tag_date(args.repo, from_tag)
        until = get_tag_date(args.repo, to_tag)
    elif args.from_tag:
        since = get_tag_date(args.repo, args.from_tag)
        until = get_tag_date(args.repo, args.to_tag) if args.to_tag else None
        if since is None:
            print(f"Could not resolve tag {args.from_tag}", file=sys.stderr)
            sys.exit(1)
    elif args.since_days:
        since = datetime.utcnow() - timedelta(days=args.since_days)
    else:
        print("Specify --auto, --from-tag, or --since-days", file=sys.stderr)
        sys.exit(1)

    print(f"Fetching merged PRs for {args.repo} since {since.date()}"
          f"{' until ' + str(until.date()) if until else ''}...")

    prs = fetch_merged_prs(args.repo, since, until)
    print(f"Found {len(prs)} merged PRs.")

    filtered = filter_noise(prs)
    print(f"{len(filtered)} PRs remain after filtering noise labels ({len(prs) - len(filtered)} dropped).")

    prompt = build_prompt(args.repo, filtered)

    if args.dry_run:
        print("\n--- PROMPT THAT WOULD BE SENT TO THE LLM ---\n")
        print(prompt)
        return

    try:
        notes = call_anthropic(prompt)
    except RuntimeError as e:
        print(f"\n[!] {e} — showing the prompt instead of generated notes.\n", file=sys.stderr)
        print(prompt)
        return

    with open(args.output, "w") as f:
        f.write(notes)

    print(f"\nRelease notes written to {args.output}\n")
    print(notes)


if __name__ == "__main__":
    main()
