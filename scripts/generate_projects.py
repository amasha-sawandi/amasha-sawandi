
import json
import os
import urllib.request
from pathlib import Path
from html import escape
from textwrap import wrap

USERNAME = "amasha-sawandi"
TOKEN = os.getenv("GITHUB_TOKEN")

ASSETS = Path("assets")
ASSETS.mkdir(exist_ok=True)

# Custom project information
PROJECT_DETAILS = {
    "dental-management-system": {
        "title": "SmileCare - Dental Management System",
        "type": "ACADEMIC GROUP PROJECT",
        "description": (
            "A dental clinic management system developed "
            "as a SLIIT academic group project."
        ),
        "label": "MY CONTRIBUTION",
        "detail": "X-Ray Lab Assistant Module"
    },

    "aiml-loan-prediction": {
        "title": "Loan Prediction System",
        "type": "ACADEMIC GROUP PROJECT",
        "description": (
            "An AI and Machine Learning based system for "
            "predicting loan approval or rejection using "
            "applicant data."
        ),
        "label": "MY CONTRIBUTION",
        "detail": "Data Preprocessing",
        "technologies": "Python | Jupyter Notebook"
    },

    "taskflow": {
        "title": "TaskFlow",
        "type": "PERSONAL PROJECT",
        "description": (
            "A modern task management web application with "
            "analytics, search, filtering and dark mode."
        ),
        "label": "TECH STACK",
        "detail": "Spring Boot | Thymeleaf | MySQL"
    }
}


def get_data(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GitHub-Profile-Generator"
    }

    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    request = urllib.request.Request(
        url, headers=headers
    )

    with urllib.request.urlopen(request) as response:
        return json.load(response)


repositories = []
page = 1

while True:
    data = get_data(
        f"https://api.github.com/users/{USERNAME}/repos"
        f"?per_page=100&page={page}&sort=updated"
    )

    if not data:
        break

    repositories.extend(data)
    page += 1


projects = [
    repo for repo in repositories
    if not repo["private"]
    and not repo["archived"]
    and repo["name"].lower() != USERNAME.lower()
]

project_links = []

for repo in projects:

    custom = PROJECT_DETAILS.get(repo["name"], {})

    name = escape(
        custom.get("title", repo["name"])
    )

    project_type = escape(
        custom.get(
            "type",
            "FORKED PROJECT"
            if repo["fork"]
            else "GITHUB PROJECT"
        )
    )

    description = custom.get(
        "description",
        repo.get("description") or "Development project"
    )

    # Get actual repository languages
    language_data = get_data(repo["languages_url"])

    sorted_languages = sorted(
        language_data,
        key=language_data.get,
        reverse=True
    )

    language_text = escape(
        custom.get("technologies")
        or " | ".join(sorted_languages[:4])
        or repo.get("language")
        or "Not specified"
    )

    detail_label = escape(
        custom.get("label", "LANGUAGES")
    )

    detail = escape(
        custom.get(
            "detail",
            " | ".join(sorted_languages[:4])
            or "See repository for details"
        )
    )

    # Wrap description instead of cutting it
    description_lines = wrap(
        description, width=85
    )

    description_svg = ""

    for i, line in enumerate(description_lines):
        y = 115 + i * 25

        description_svg += f"""
        <text x="35" y="{y}"
              fill="#DDD6FE"
              font-size="18">
          {escape(line)}
        </text>
        """

    divider_y = 115 + len(description_lines) * 25
    label_y = divider_y + 30
    detail_y = label_y + 30
    footer_line_y = detail_y + 25
    footer_y = footer_line_y + 35
    height = footer_y + 30

    filename = f"project-{repo['id']}.svg"

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="1000" height="{height}"
     viewBox="0 0 1000 {height}">

  <defs>
    <linearGradient id="bg"
                    x1="0%" y1="0%"
                    x2="100%" y2="100%">
      <stop offset="0%" stop-color="#181326"/>
      <stop offset="100%" stop-color="#302044"/>
    </linearGradient>
  </defs>

  <rect x="2" y="2"
        width="996" height="{height-4}"
        rx="20"
        fill="url(#bg)"
        stroke="#A78BFA"
        stroke-width="2"/>

  <g font-family="Arial, sans-serif">

    <text x="35" y="35"
          fill="#C4B5FD"
          font-size="14"
          font-weight="bold">
      {project_type}
    </text>

    <text x="35" y="78"
          fill="#FFFFFF"
          font-size="30"
          font-weight="bold">
      {name}
    </text>

    {description_svg}

    <line x1="35" y1="{divider_y}"
          x2="965" y2="{divider_y}"
          stroke="#594477"/>

    <text x="35" y="{label_y}"
          fill="#C4B5FD"
          font-size="13"
          font-weight="bold">
      {detail_label}
    </text>

    <text x="35" y="{detail_y}"
          fill="#FFFFFF"
          font-size="20"
          font-weight="bold">
      {detail}
    </text>

    <line x1="35" y1="{footer_line_y}"
          x2="965" y2="{footer_line_y}"
          stroke="#594477"/>

    <circle cx="43"
            cy="{footer_y-6}"
            r="6"
            fill="#A78BFA"/>

    <text x="58" y="{footer_y}"
          fill="#DDD6FE"
          font-size="16">
      {language_text}
    </text>

    <text x="965" y="{footer_y}"
          text-anchor="end"
          fill="#E9D5FF"
          font-size="16">
      View Repository
    </text>

  </g>
</svg>
"""

    (ASSETS / filename).write_text(
        svg, encoding="utf-8"
    )

    project_links.append(
        f'[![{repo["name"]}](./assets/{filename})]'
        f'({repo["html_url"]})'
    )


readme = Path("README.md")
content = readme.read_text(encoding="utf-8")

start = "<!-- PROJECTS:START -->"
end = "<!-- PROJECTS:END -->"

if start not in content or end not in content:
    raise RuntimeError(
        "Project markers missing in README.md"
    )

before, remaining = content.split(start, 1)
_, after = remaining.split(end, 1)

generated = "\n\n".join(project_links)

updated = (
    before + start + "\n\n"
    + generated + "\n\n"
    + end + after
)

readme.write_text(updated, encoding="utf-8")

print(
    f"Successfully generated {len(projects)} project cards."
)
