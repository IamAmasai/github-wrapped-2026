#!/usr/bin/env python3
"""
fetch_stats.py — build your own GitHub Wrapped.

Fetches a GitHub user's year-in-review stats and prints the WRAPPED config
object (as JSON) that index.html expects. Paste the output into the
`const WRAPPED = {...}` block at the top of the script in index.html.

Usage:
    python3 fetch_stats.py USERNAME [--year 2026]

    # Recommended (full, accurate numbers — same source as the profile graph):
    GITHUB_TOKEN=ghp_xxx python3 fetch_stats.py USERNAME

Sources (see README.md for the full breakdown):
  * PRIMARY — GitHub GraphQL API, `contributionsCollection` +
    `contributionCalendar`. This is the same source GitHub's own profile
    contribution graph (and GitHub Unwrapped) uses, so totals, the monthly
    curve, the busiest day and commit counts match what the profile shows.
    GraphQL REQUIRES a token: set GITHUB_TOKEN to any personal access token
    (no special scopes needed for public data).
  * FALLBACK — REST search API, used automatically when no token is set.
    The commit search endpoint undercounts versus the contributions calendar
    (it only sees commits reachable from default branches of repos you can
    access, and misses some contribution types), so treat fallback totals as
    a floor, not the headline. PR opened/merged counts, the public repo
    count and the language list always come from REST, token or not.

Stdlib only. No dependencies.
"""

import json
import os
import sys
import urllib.parse
import urllib.request

API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()


def http_json(url, data=None, graphql=False):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-wrapped-2026/fetch_stats",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


# --------------------------------------------------------------------------
# GraphQL (primary): contributions calendar — the profile-graph source
# --------------------------------------------------------------------------

GRAPHQL_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    name
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { contributionCount date }
        }
      }
    }
  }
}
"""


def graphql_year(username, year):
    """Return (total_contributions, total_commits, monthly[12], busiest(day,count), prs_opened)."""
    payload = {
        "query": GRAPHQL_QUERY,
        "variables": {
            "login": username,
            "from": f"{year}-01-01T00:00:00Z",
            "to": f"{year}-12-31T23:59:59Z",
        },
    }
    data = http_json(f"{API}/graphql", data=payload, graphql=True)
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    coll = data["data"]["user"]["contributionsCollection"]
    cal = coll["contributionCalendar"]
    monthly = [0] * 12
    busiest_date, busiest_count = None, -1
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            y, m, _d = day["date"].split("-")
            if int(y) != year:
                continue
            monthly[int(m) - 1] += day["contributionCount"]
            if day["contributionCount"] > busiest_count:
                busiest_count = day["contributionCount"]
                busiest_date = day["date"]
    return {
        "name": data["data"]["user"].get("name"),
        "contributions": cal["totalContributions"],
        "commits": coll["totalCommitContributions"],
        "monthly": monthly,
        "busiest": (busiest_date, busiest_count),
        "prsOpened": coll["totalPullRequestContributions"],
    }


# --------------------------------------------------------------------------
# REST (fallback + PR merges, repos, languages)
# --------------------------------------------------------------------------

def search_total(query):
    q = urllib.parse.quote(query)
    return http_json(f"{API}/search/issues?q={q}&per_page=1")["total_count"]


def search_commits_total(query):
    q = urllib.parse.quote(query)
    return http_json(f"{API}/search/commits?q={q}&per_page=1")["total_count"]


def rest_year(username, year):
    """Fallback year stats from the REST search API (undercounts vs GraphQL)."""
    monthly = []
    for m in range(1, 13):
        last = [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28,
                31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
        rng = f"{year}-{m:02d}-01..{year}-{m:02d}-{last:02d}"
        monthly.append(search_commits_total(f"author:{username} author-date:{rng}"))
    commits = sum(monthly)
    prs_opened = search_total(f"author:{username} type:pr created:{year}-01-01..{year}-12-31")
    return {
        "name": None,
        "contributions": commits + prs_opened,  # floor only — see module docstring
        "commits": commits,
        "monthly": monthly,
        "busiest": (None, None),
        "prsOpened": prs_opened,
    }


def rest_extras(username, year):
    """PR merges, public repo count, languages, display name — always via REST."""
    user = http_json(f"{API}/users/{username}")
    prs_merged = search_total(
        f"author:{username} type:pr is:merged merged:{year}-01-01..{year}-12-31"
    )
    repos, page = [], 1
    while True:
        batch = http_json(f"{API}/users/{username}/repos?per_page=100&page={page}&type=owner")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    public_repos = [r for r in repos if not r.get("private")]
    langs = []
    for r in public_repos:
        lang = r.get("language")
        if lang and lang not in langs:
            langs.append(lang)
    return {
        "name": user.get("name"),
        "prsMerged": prs_merged,
        "repos": len(public_repos),
        "languages": langs,
    }


# --------------------------------------------------------------------------

MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]


def pretty_date(iso):
    if not iso:
        return None
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTH_NAMES[int(m) - 1]} {y}"


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    username = argv[1]
    year = 2026
    if "--year" in argv:
        year = int(argv[argv.index("--year") + 1])
    prev = year - 1

    source = "GraphQL contributions calendar" if TOKEN else "REST search fallback (undercounts)"
    print(f"# Stats for {username}, {year} vs {prev} — source: {source}", file=sys.stderr)

    fetch_year = graphql_year if TOKEN else rest_year
    cur = fetch_year(username, year)
    prv = fetch_year(username, prev)
    extras = rest_extras(username, year)

    prs_opened = cur["prsOpened"]
    prs_merged = extras["prsMerged"]
    merge_rate = round(100 * prs_merged / prs_opened) if prs_opened else 0
    growth = round(cur["contributions"] / prv["contributions"]) if prv["contributions"] else 0

    wrapped = {
        "username": username,
        "name": cur.get("name") or extras.get("name") or username,
        "year": year,
        "contributions": cur["contributions"],
        "contributionsPrevYear": prv["contributions"],
        "commits": cur["commits"],
        "commitsPrevYear": prv["commits"],
        "growthX": growth,
        "prsOpened": prs_opened,
        "prsMerged": prs_merged,
        "mergeRate": merge_rate,
        "repos": extras["repos"],
        "monthlyContributions": cur["monthly"],
        "busiestDayCount": cur["busiest"][1],
        "busiestDayDate": pretty_date(cur["busiest"][0]),
        "languages": extras["languages"],
    }
    print(json.dumps(wrapped, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
