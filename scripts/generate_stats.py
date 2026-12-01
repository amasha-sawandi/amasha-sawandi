
import os
import json
import urllib.request
from pathlib import Path
from datetime import date, timedelta, timezone, datetime

USERNAME = "amasha-sawandi"
TOKEN = os.environ["GITHUB_TOKEN"]

today = datetime.now(timezone.utc).date()
start = today - timedelta(days=364)

query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
    }
    followers {
      totalCount
    }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

payload = {
    "query": query,
    "variables": {
        "login": USERNAME,
        "from": f"{start}T00:00:00Z",
        "to": f"{today}T23:59:59Z"
    }
}

request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps(payload).encode(),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "Profile-Stats-Generator"
    }
)

with urllib.request.urlopen(request) as response:
    result = json.load(response)

if result.get("errors"):
    raise RuntimeError(result["errors"])

user = result["data"]["user"]
stats = user["contributionsCollection"]
calendar = stats["contributionCalendar"]

days = {
    date.fromisoformat(day["date"]): day["contributionCount"]
    for week in calendar["weeks"]
    for day in week["contributionDays"]
}

longest = 0
streak = 0

for i in range(365):
    day = start + timedelta(days=i)

    if days.get(day, 0) > 0:
        streak += 1
        longest = max(longest, streak)
    else:
        streak = 0

current = 0
day = today

if days.get(day, 0) == 0:
    day -= timedelta(days=1)

while day >= start and days.get(day, 0) > 0:
    current += 1
    day -= timedelta(days=1)

metrics = [
    ("Public Repositories", user["repositories"]["totalCount"]),
    ("Followers", user["followers"]["totalCount"]),
    ("Commits", stats["totalCommitContributions"]),
    ("Pull Requests", stats["totalPullRequestContributions"]),
    ("Issues", stats["totalIssueContributions"])
]

rows = ""

for i, (label, value) in enumerate(metrics):
    y = 120 + i * 43

    rows += f"""
    <text x="40" y="{y}" fill="#DDD6FE"
          font-size="19">{label}</text>
    <text x="450" y="{y}" fill="#FFFFFF"
          text-anchor="end" font-size="21"
          font-weight="bold">{value}</text>
    """

svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="1000" height="365"
     viewBox="0 0 1000 365">

  <defs>
    <linearGradient id="bg" x1="0%" y1="0%"
                    x2="100%" y2="100%">
      <stop offset="0%" stop-color="#181326"/>
      <stop offset="100%" stop-color="#302044"/>
    </linearGradient>
  </defs>

  <rect x="2" y="2" width="996" height="361"
        rx="20" fill="url(#bg)"
        stroke="#A78BFA" stroke-width="2"/>

  <g font-family="Arial, sans-serif">

    <text x="40" y="45" fill="#C4B5FD"
          font-size="14" font-weight="bold">
      GITHUB ACTIVITY
    </text>

    <text x="40" y="80" fill="#FFFFFF"
          font-size="28" font-weight="bold">
      GitHub Statistics
    </text>

    {rows}

    <rect x="500" y="95" width="460" height="225"
          rx="15" fill="#38294F"
          stroke="#594477"/>

    <text x="730" y="125" text-anchor="middle"
          fill="#C4B5FD" font-size="14">
      TOTAL CONTRIBUTIONS
    </text>

    <text x="730" y="175" text-anchor="middle"
          fill="#FFFFFF" font-size="40"
          font-weight="bold">
      {calendar["totalContributions"]}
    </text>

    <line x1="525" y1="195" x2="935" y2="195"
          stroke="#594477"/>

    <text x="615" y="250" text-anchor="middle"
          fill="#FFFFFF" font-size="34">
      {current}
    </text>

    <text x="845" y="250" text-anchor="middle"
          fill="#FFFFFF" font-size="34">
      {longest}
    </text>

    <text x="615" y="280" text-anchor="middle"
          fill="#C4B5FD" font-size="16">
      Current Streak
    </text>

    <text x="845" y="280" text-anchor="middle"
          fill="#C4B5FD" font-size="16">
      Longest Streak
    </text>

    <text x="500" y="345" text-anchor="middle"
          fill="#C4B5FD" font-size="13">
      Activity: Last 365 days · Automatically updated
    </text>

  </g>
</svg>
"""

Path("assets").mkdir(exist_ok=True)
Path("assets/github-stats.svg").write_text(
    svg, encoding="utf-8"
)

readme = Path("README.md")
content = readme.read_text(encoding="utf-8")

start_marker = "<!-- STATS:START -->"
end_marker = "<!-- STATS:END -->"

before, remaining = content.split(start_marker, 1)
_, after = remaining.split(end_marker, 1)

updated = (
    before + start_marker + "\n\n"
    + "![GitHub Statistics](./assets/github-stats.svg)"
    + "\n\n" + end_marker + after
)

readme.write_text(updated, encoding="utf-8")

print("GitHub statistics generated successfully.")
