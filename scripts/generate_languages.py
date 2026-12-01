
import os
import json
import urllib.request
from pathlib import Path
from collections import Counter
from html import escape

USERNAME = "amasha-sawandi"
TOKEN = os.getenv("GITHUB_TOKEN")

def get_data(url):
    headers = {
        "User-Agent": "Profile-Language-Generator",
        "Accept": "application/vnd.github+json"
    }

    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    request = urllib.request.Request(url, headers=headers)

    with urllib.request.urlopen(request) as response:
        return json.load(response)

languages = Counter()
page = 1

while True:
    repos = get_data(
        f"https://api.github.com/users/{USERNAME}/repos"
        f"?per_page=100&page={page}"
    )

    if not repos:
        break

    for repo in repos:
        if (
            repo["private"]
            or repo["fork"]
            or repo["archived"]
            or repo["name"].lower() == USERNAME.lower()
        ):
            continue

        languages.update(get_data(repo["languages_url"]))

    page += 1

total = sum(languages.values())
items = languages.most_common(6)

remaining = total - sum(value for _, value in items)

if remaining > 0:
    items.append(("Other", remaining))

colors = [
    "#A78BFA",
    "#E9A5C8",
    "#7965CB",
    "#D8B4FE",
    "#818CF8",
    "#C084FC",
    "#DDD6FE"
]

height = 190 + len(items) * 65
bars = ""
rows = ""
x = 40

for i, (language, value) in enumerate(items):
    percentage = value / total * 100
    width = percentage * 9.2
    color = colors[i]
    y = 170 + i * 65

    bars += f"""
    <rect x="{x}" y="105"
          width="{width}" height="18"
          fill="{color}"/>
    """

    rows += f"""
    <circle cx="48" cy="{y-5}" r="6"
            fill="{color}"/>

    <text x="65" y="{y}" fill="#FFFFFF"
          font-size="20">
      {escape(language)}
    </text>

    <text x="960" y="{y}" fill="#DDD6FE"
          font-size="18" text-anchor="end">
      {percentage:.1f}%
    </text>

    <rect x="40" y="{y+15}" width="920"
          height="8" rx="4" fill="#38294F"/>

    <rect x="40" y="{y+15}" width="{width}"
          height="8" rx="4" fill="{color}"/>
    """

    x += width

if not items:
    rows = """
    <text x="40" y="160" fill="#DDD6FE"
          font-size="18">
      No language data available yet.
    </text>
    """

svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="1000" height="{height}"
     viewBox="0 0 1000 {height}">

  <rect x="2" y="2" width="996"
        height="{height-4}" rx="20"
        fill="#181326"
        stroke="#A78BFA" stroke-width="2"/>

  <g font-family="Arial, sans-serif">

    <text x="40" y="40" fill="#C4B5FD"
          font-size="14" font-weight="bold">
      REPOSITORY LANGUAGES
    </text>

    <text x="40" y="80" fill="#FFFFFF"
          font-size="30" font-weight="bold">
      Most Used Languages
    </text>

    {bars}

    {rows}

    <text x="500" y="{height-20}"
          text-anchor="middle"
          fill="#C4B5FD" font-size="14">
      Automatically updated - Public repositories
    </text>

  </g>
</svg>
"""

Path("assets").mkdir(exist_ok=True)

Path("assets/languages.svg").write_text(
    svg, encoding="utf-8"
)

print("Language statistics generated successfully.")
