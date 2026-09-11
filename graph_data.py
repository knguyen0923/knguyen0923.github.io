#!/usr/bin/env python3
"""
Build the concept graph from your real GitHub repos.

    python3 graph_data.py yourusername

Prints a JavaScript GRAPH object. Paste it over the placeholder GRAPH
in index.html.

How concepts are derived:
  - Repo topics (the tags on the repo page). These are the good ones,
    because you chose them and they describe ideas, not just syntax.
  - Languages, from the languages endpoint, filtered to ones that make up
    a real share of the repo so a stray .sh file doesn't become a concept.

The graph is only as good as your topics. If your repos have none, you'll
get a language chart, which is much less interesting than a concept map.
Spending twenty minutes adding 3-5 topics per repo is the highest-leverage
thing you can do here -- and it improves GitHub search for you anyway.

No auth needed for public repos, but unauthenticated requests are limited
to 60/hour. Set GITHUB_TOKEN to raise that to 5000.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"

# Languages that are noise as "concepts" on almost any repo.
SKIP_LANGS = {
    "HTML", "CSS", "SCSS", "Shell", "Makefile", "Dockerfile",
    "Batchfile", "PowerShell", "Roff", "M4", "Vim Script",
}

# Minimum share of a repo's bytes before a language counts.
LANG_SHARE = 0.12

# Concepts appearing in fewer than this many repos are dropped, since a
# node with one edge tells the viewer nothing about what recurs.
MIN_DEGREE = 2


def get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "portfolio-graph",
    })
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "", text.lower())[:24]


def pretty(topic):
    """github topics are kebab-case; make them readable."""
    special = {
        "ml": "Machine learning", "nlp": "NLP", "llm": "LLMs",
        "api": "APIs", "ci": "CI", "cli": "CLIs", "ux": "UX",
        "postgres": "Postgres", "postgresql": "Postgres",
        "k8s": "Kubernetes", "kubernetes": "Kubernetes",
    }
    if topic in special:
        return special[topic]
    return topic.replace("-", " ").capitalize()


def build(user):
    repos = get(f"{API}/users/{user}/repos?per_page=100&sort=updated")
    repos = [r for r in repos if not r.get("fork") and not r.get("archived")]
    if not repos:
        sys.exit(f"no public non-fork repos found for {user}")

    projects, links = [], []
    labels, degree = {}, {}

    for repo in repos:
        pid = slug(repo["name"])
        if not pid:
            continue
        projects.append({"id": pid, "label": repo["name"]})

        found = set()

        for topic in repo.get("topics", []):
            cid = slug(topic)
            if cid:
                found.add(cid)
                labels[cid] = pretty(topic)

        try:
            langs = get(repo["languages_url"])
        except urllib.error.HTTPError:
            langs = {}
        total = sum(langs.values()) or 1
        for name, count in langs.items():
            if name in SKIP_LANGS or count / total < LANG_SHARE:
                continue
            cid = slug(name)
            if cid:
                found.add(cid)
                labels[cid] = name

        for cid in found:
            links.append([pid, cid])
            degree[cid] = degree.get(cid, 0) + 1

    keep = {c for c, d in degree.items() if d >= MIN_DEGREE}
    links = [l for l in links if l[1] in keep]
    linked = {l[0] for l in links}
    projects = [p for p in projects if p["id"] in linked]

    if not keep:
        sys.exit(
            "Nothing appears in more than one repo, so there's no graph to "
            "draw yet. Add topics to your repos and run this again."
        )

    concepts = sorted(
        ({"id": c, "label": labels[c]} for c in keep),
        key=lambda c: -degree[c["id"]],
    )
    return {"projects": projects, "concepts": concepts, "links": links}


def emit(graph):
    print("var GRAPH = " + json.dumps(graph, indent=2) + ";")
    print(
        f"\n// {len(graph['projects'])} projects, "
        f"{len(graph['concepts'])} concepts, {len(graph['links'])} links",
        file=sys.stderr,
    )
    if len(graph["concepts"]) > 14:
        print(
            "// Over 14 concepts gets crowded. Raise MIN_DEGREE to 3 to thin it.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python3 graph_data.py yourusername")
    emit(build(sys.argv[1]))
