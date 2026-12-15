#!/usr/bin/env python3
"""Refresh data/activity.json from GitHub's GraphQL API.

Needs only the workflow's built-in GITHUB_TOKEN, so it sees exactly what a
visitor sees: public contributions and public, non-fork repositories.
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "")
OUT = Path(__file__).resolve().parent.parent / "data" / "activity.json"
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes { languages(first: 30) { edges { size node { name } } } }
    }
  }
}"""


def main():
    if not USER:
        sys.exit("Set PROFILE_USER to your GitHub username.")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme-designs"})
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors") or not body.get("data", {}).get("user"):
        sys.exit(f"GitHub returned no usable data: {body.get('errors')}")
    user = body["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [[d["date"], d["contributionCount"]] for w in cal["weeks"] for d in w["contributionDays"]]
    if len(days) < 300:
        sys.exit("Contribution calendar looks incomplete, keeping the previous graphic.")
    langs = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            langs[edge["node"]["name"]] = langs.get(edge["node"]["name"], 0) + edge["size"]
    OUT.write_text(json.dumps({
        "generated": dt.datetime.now(dt.timezone.utc).date().isoformat(),
        "total": cal["totalContributions"],
        "days": days,
        "languages": dict(sorted(langs.items(), key=lambda kv: -kv[1])),
    }) + "\n", "utf-8")


if __name__ == "__main__":
    main()
