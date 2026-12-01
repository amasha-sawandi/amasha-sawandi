
import json
import os
import urllib.request
from pathlib import Path
from html import escape
from textwrap import shorten

USERNAME = "amasha-sawandi"

ASSETS = Path("assets")
ASSETS.mkdir(exist_ok=True)

repositories = []
page = 1

while True:
    url = (
        f"https://api.github.com/users/{USERNAME}/repos"
        f"?per_page=100&page={page}&sort=updated"
    )

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GitHub-Profile-Generator"
    }

    token = os.getenv("GITHUB_TOKEN")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(url, headers=headers)

    with urllib.request.urlopen(request) as response:
        data = json.load(response)

    if not data:
        break

    repositories.extend(data)
    page += 1

projects = [
    repo for repo in repositories
    if not repo["private"]
    and not repo["fork"]
    and not repo["archived"]
    and repo["name"].lower() != USERNAME.lower()
]

project_links = []

for repo in projects:

    name = escape(shorten(repo["name"], width=45))
    description = escape(shorten(
        repo.get("description") or "Personal development project",
        width=75,
        placeholder="..."
    ))

    language = escape(repo.get("language") or "Not specified")
    stars = repo["stargazers_count"]
    forks = repo["forks_count"]

    filename = f"project-{repo['id']}.svg"

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="1000" height="210"
     viewBox="0 0 1000 210">

  <defs>
    <linearGradient id="bg" x1="0%" y1="0%"
                    x2="100%" y2="100%">
      <stop offset="0%" stop-color="#181326"/>
      <stop offset="100%" stop-color="#302044"/>
    </linearGradient>
  </defs>

  <rect x="2" y="2" width="996" height="206"
        rx="18" fill="url(#bg)"
        stroke="#A78BFA" stroke-width="2"/>

  <g font-family="Arial, sans-serif">

    <text x="35" y="35" fill="#C4B5FD"
          font-size="13" font-weight="bold">
      GITHUB PROJECT
    </text>

    <text x="35" y="78" fill="#FFFFFF"
          font-size="30" font-weight="bold">
      {name}
    </text>

    <text x="35" y="115" fill="#DDD6FE"
          font-size="18">
      {description}
    </text>

    <line x1="35" y1="137" x2="965" y2="137"
          stroke="#594477"/>

    <circle cx="43" cy="173" r="6"
            fill="#A78BFA"/>

    <text x="58" y="179" fill="#DDD6FE"
          font-size="16">
      {language}
    </text>

    <text x="450" y="179" fill="#C4B5FD"
          font-size="16">
      Stars: {stars}
    </text>

    <text x="600" y="179" fill="#C4B5FD"
          font-size="16">
      Forks: {forks}
    </text>

    <text x="965" y="179" text-anchor="end"
          fill="#E9D5FF" font-size="16">
      View Repository
    </text>

  </g>
</svg>
"""

    (ASSETS / filename).write_text(svg, encoding="utf-8")

    project_links.append(
        f'[![{repo["name"]}](./assets/{filename})]'
        f'({repo["html_url"]})'
    )

readme = Path("README.md")
content = readme.read_text(encoding="utf-8")

start = "<!-- PROJECTS:START -->"
end = "<!-- PROJECTS:END -->"

if start not in content or end not in content:
    raise RuntimeError("Project markers missing in README.md")

before, remaining = content.split(start, 1)
_, after = remaining.split(end, 1)

generated = "\n\n".join(project_links)

updated = (
    before + start + "\n\n"
    + generated + "\n\n"
    + end + after
)

readme.write_text(updated, encoding="utf-8")

print(f"Successfully generated {len(projects)} project cards.")
