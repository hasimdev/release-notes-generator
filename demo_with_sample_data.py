#!/usr/bin/env python3
"""
Demo runner using realistic fixture data, so the pipeline can be
verified end-to-end without depending on live GitHub API rate limits
(useful for demos, CI, and this sandbox, which shares an IP that's
already hit GitHub's 60 req/hr unauthenticated limit).

Run this to see: PR ingestion -> noise filtering -> prompt construction.
Run generate_release_notes.py against a real repo (with GITHUB_TOKEN
and ANTHROPIC_API_KEY set) for the real thing.
"""

from generate_release_notes import filter_noise, build_prompt

SAMPLE_MERGED_PRS = [
    {"number": 412, "title": "Add dark mode toggle to settings page",
     "labels": [{"name": "feature"}],
     "body": "Users can now switch between light and dark themes from Settings > Appearance."},
    {"number": 415, "title": "Fix crash when exporting CSV with empty rows",
     "labels": [{"name": "bug"}],
     "body": "Exporting a report with no data rows previously threw a null pointer exception."},
    {"number": 417, "title": "Bump lodash to 4.17.21",
     "labels": [{"name": "dependencies"}],
     "body": "Routine dependency bump, no functional change."},
    {"number": 419, "title": "Refactor internal auth token cache",
     "labels": [{"name": "chore"}],
     "body": "Internal cleanup only, not user visible."},
    {"number": 421, "title": "Support bulk-archive of projects",
     "labels": [{"name": "feature"}],
     "body": "Adds a multi-select action in the projects list to archive several projects at once."},
    {"number": 423, "title": "BREAKING: remove deprecated v1 export endpoint",
     "labels": [{"name": "breaking-change"}],
     "body": "The /api/v1/export endpoint is removed. Clients must migrate to /api/v2/export."},
    {"number": 425, "title": "Improve loading performance on dashboard",
     "labels": [{"name": "performance"}],
     "body": "Dashboard initial load time reduced by ~40% by lazy-loading widgets below the fold."},
    {"number": 427, "title": "Update internal CI runner image",
     "labels": [{"name": "ci"}],
     "body": "No user-facing impact."},
]

if __name__ == "__main__":
    print(f"Total sample PRs: {len(SAMPLE_MERGED_PRS)}")
    filtered = filter_noise(SAMPLE_MERGED_PRS)
    print(f"After filtering noise labels (chore/ci/dependencies/etc.): {len(filtered)}\n")

    for pr in filtered:
        print(f"  kept: #{pr['number']} {pr['title']}")

    prompt = build_prompt("acme/sample-app", filtered)
    print("\n--- PROMPT SENT TO THE LLM ---\n")
    print(prompt)
