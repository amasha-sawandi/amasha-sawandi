
import json
import os
import hashlib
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


# GitHub API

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

    with urllib.request.urlopen(
        request, timeout=30
    ) as response:
        return json.load(response)


# Fetch repositories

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


# Generate animated snowfall

def generate_snowfall(height):

    snowfall = ""

    snow_positions = [
        (25, 2, 9, 0),
        (110, 3, 12, -4),
        (215, 2, 10, -2),
        (325, 3, 14, -7),
        (430, 2, 11, -3),
        (540, 3, 8, -5),
        (650, 2, 13, -8),
        (760, 3, 10, -1),
        (870, 2, 12, -6),
        (975, 3, 11, -4)
    ]

    for x, radius, duration, delay in snow_positions:

        snowfall += f"""
        <circle cx="{x}" cy="0"
                r="{radius}" fill="#FFFFFF"
                opacity=".65">

          <animate attributeName="cy"
                   from="-10" to="{height + 10}"
                   dur="{duration}s"
                   begin="{delay}s"
                   repeatCount="indefinite"/>

        </circle>
        """

    return snowfall


# Generate project cards

for repo in projects:

    custom = PROJECT_DETAILS.get(
        repo["name"], {}
    )

    name = custom.get(
        "title", repo["name"]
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
        repo.get("description")
        or "Development project"
    )

    # Get actual repository languages

    language_data = get_data(
        repo["languages_url"]
    )

    sorted_languages = sorted(
        language_data,
        key=language_data.get,
        reverse=True
    )

    language_text = custom.get(
        "technologies"
    ) or " | ".join(
        sorted_languages[:4]
    ) or repo.get(
        "language"
    ) or "Not specified"

    detail_label = escape(
        custom.get("label", "LANGUAGES")
    )

    detail = custom.get(
        "detail",
        " | ".join(sorted_languages[:4])
        or "See repository for details"
    )

    # Dynamic text wrapping

    title_lines = wrap(name, width=48)

    title_svg = ""

    for i, line in enumerate(title_lines):

        y = 100 + i * 36

        title_svg += f"""
        <text x="39" y="{y + 4}"
              fill="#080610"
              opacity=".8"
              font-size="32"
              font-weight="bold">
          {escape(line)}
        </text>

        <text x="35" y="{y}"
              fill="url(#titleGradient)"
              font-size="32"
              font-weight="bold">
          {escape(line)}
        </text>
        """

    description_start = (
        100 + len(title_lines) * 36
    )

    description_lines = wrap(
        description, width=85
    )

    description_svg = ""

    for i, line in enumerate(
        description_lines
    ):

        y = description_start + i * 25

        description_svg += f"""
        <text x="35" y="{y}"
              fill="#DDD6FE"
              font-size="18">
          {escape(line)}
        </text>
        """

    # Dynamic card height

    detail_lines = wrap(
        detail, width=76
    )

    detail_box_y = (
        description_start
        + len(description_lines) * 25
        + 10
    )

    detail_box_height = (
        65 + len(detail_lines) * 25
    )

    label_y = detail_box_y + 27

    detail_svg = ""

    for i, line in enumerate(detail_lines):

        y = detail_box_y + 57 + i * 25

        detail_svg += f"""
        <text x="55" y="{y}"
              fill="#FFFFFF"
              font-size="20"
              font-weight="bold">
          {escape(line)}
        </text>
        """

    footer_y = (
        detail_box_y
        + detail_box_height
        + 40
    )

    language_lines = wrap(
        language_text, width=60
    )

    language_svg = ""

    for i, line in enumerate(language_lines):

        y = footer_y + i * 22

        language_svg += f"""
        <text x="55" y="{y}"
              fill="#DDD6FE"
              font-size="16">
          {escape(line)}
        </text>
        """

    height = (
        footer_y
        + max(0, len(language_lines) - 1) * 22
        + 40
    )

    snowfall = generate_snowfall(height)

    filename = f"project-{repo['id']}.svg"

    # Winter SVG Design

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="1000" height="{height}"
     viewBox="0 0 1000 {height}">

  <defs>

    <linearGradient id="bg"
                    x1="0%" y1="0%"
                    x2="100%" y2="100%">

      <stop offset="0%"
            stop-color="#100D1C"/>

      <stop offset="55%"
            stop-color="#251638"/>

      <stop offset="100%"
            stop-color="#493061"/>

    </linearGradient>

    <linearGradient id="glass"
                    x1="0%" y1="0%"
                    x2="0%" y2="100%">

      <stop offset="0%"
            stop-color="#594477"/>

      <stop offset="100%"
            stop-color="#281D3B"/>

    </linearGradient>

    <linearGradient id="snow"
                    x1="0%" y1="0%"
                    x2="0%" y2="100%">

      <stop offset="0%"
            stop-color="#FFFFFF"/>

      <stop offset="100%"
            stop-color="#D8C8FF"/>

    </linearGradient>

    <linearGradient id="titleGradient">

      <stop offset="0%"
            stop-color="#FFFFFF"/>

      <stop offset="100%"
            stop-color="#C4B5FD"/>

    </linearGradient>

    <radialGradient id="glow">

      <stop offset="0%"
            stop-color="#B69CFF"
            stop-opacity=".35"/>

      <stop offset="100%"
            stop-color="#B69CFF"
            stop-opacity="0"/>

    </radialGradient>

    <clipPath id="frame">

      <rect x="2" y="2"
            width="996"
            height="{height - 4}"
            rx="22"/>

    </clipPath>

    <g id="flake"
       stroke="#FFFFFF"
       stroke-width="1.5"
       stroke-linecap="round">

      <path d="M-8 0 H8 M0 -8 V8
               M-6 -6 L6 6 M-6 6 L6 -6"/>

    </g>

  </defs>

  <!-- Main Background -->

  <rect x="2" y="2"
        width="996"
        height="{height - 4}"
        rx="22"
        fill="url(#bg)"
        stroke="#A78BFA"
        stroke-width="2"/>

  <g clip-path="url(#frame)">

    <!-- Purple Glow -->

    <ellipse cx="850" cy="60"
             rx="250" ry="160"
             fill="url(#glow)"/>

    <!-- Top Snow Layer -->

    <path d="M0 0 H1000 V13
             Q975 25 950 13
             T900 13 T850 13
             T800 13 T750 13
             T700 13 T650 13
             T600 13 T550 13
             T500 13 T450 13
             T400 13 T350 13
             T300 13 T250 13
             T200 13 T150 13
             T100 13 T50 13
             T0 13 Z"
          fill="url(#snow)"/>

    <!-- Decorative Snowflakes -->

    <g opacity=".55">

      <use href="#flake"
           transform="translate(930 75) scale(1.7)"/>

      <use href="#flake"
           transform="translate(875 105)"/>

      <use href="#flake"
           transform="translate(975 150)"/>

      <use href="#flake"
           transform="translate(20 {height - 55})"/>

    </g>

    <g font-family="Arial, Helvetica, sans-serif">

      <!-- Project Type Badge -->

      <rect x="35" y="28"
            width="275" height="30"
            rx="15"
            fill="#594477"
            stroke="#A78BFA"/>

      <text x="172.5" y="48"
            text-anchor="middle"
            fill="#E9D5FF"
            font-size="12"
            font-weight="bold"
            letter-spacing="1">
        {project_type}
      </text>

      <!-- Winter Edition Label -->

      <text x="960" y="48"
            text-anchor="end"
            fill="#C4B5FD"
            font-size="12"
            letter-spacing="2">
        WINTER EDITION
      </text>

      <!-- Project Title -->

      {title_svg}

      <!-- Description -->

      {description_svg}

      <!-- 3D Contribution Box Shadow -->

      <rect x="39"
            y="{detail_box_y + 6}"
            width="930"
            height="{detail_box_height}"
            rx="14"
            fill="#080610"
            opacity=".65"/>

      <!-- Frosted Glass Box -->

      <rect x="35"
            y="{detail_box_y}"
            width="930"
            height="{detail_box_height}"
            rx="14"
            fill="url(#glass)"
            stroke="#8D72C5"/>

      <!-- Glass Highlight -->

      <rect x="38"
            y="{detail_box_y + 3}"
            width="924"
            height="{detail_box_height - 6}"
            rx="11"
            fill="none"
            stroke="#FFFFFF"
            stroke-opacity=".1"/>

      <!-- Contribution Label -->

      <text x="55"
            y="{label_y}"
            fill="#C4B5FD"
            font-size="13"
            font-weight="bold"
            letter-spacing="1">
        {detail_label}
      </text>

      {detail_svg}

      <!-- Language Indicator -->

      <circle cx="40"
              cy="{footer_y - 6}"
              r="5"
              fill="#A78BFA"/>

      {language_svg}

      <!-- Repository Button Shadow -->

      <rect x="759"
            y="{footer_y - 22}"
            width="206"
            height="36"
            rx="18"
            fill="#080610"
            opacity=".6"/>

      <!-- Repository Button -->

      <rect x="755"
            y="{footer_y - 26}"
            width="206"
            height="36"
            rx="18"
            fill="#594477"
            stroke="#A78BFA"/>

      <text x="858"
            y="{footer_y - 3}"
            text-anchor="middle"
            fill="#FFFFFF"
            font-size="15"
            font-weight="bold">
        View Repository →
      </text>

    </g>

    <!-- Animated Snowfall -->

    <g>
      {snowfall}
    </g>

    <!-- Bottom Snow Layer -->

    <path d="M0 {height - 10}
             Q75 {height - 20}
             150 {height - 10}
             T300 {height - 10}
             T450 {height - 10}
             T600 {height - 10}
             T750 {height - 10}
             T900 {height - 10}
             T1050 {height - 10}
             V{height} H0 Z"
          fill="url(#snow)"
          opacity=".9"/>

  </g>

</svg>
"""

    # Save generated SVG

    (ASSETS / filename).write_text(
        svg, encoding="utf-8"
    )

    # Automatic image cache version

    version = hashlib.sha256(
        svg.encode("utf-8")
    ).hexdigest()[:10]

    project_links.append(
        f'[![{repo["name"]}]'
        f'(./assets/{filename}?v={version})]'
        f'({repo["html_url"]})'
    )


# Update README automatically

readme = Path("README.md")

content = readme.read_text(
    encoding="utf-8"
)

start = "<!-- PROJECTS:START -->"
end = "<!-- PROJECTS:END -->"

if start not in content or end not in content:

    raise RuntimeError(
        "Project markers missing in README.md"
    )

before, remaining = content.split(
    start, 1
)

_, after = remaining.split(
    end, 1
)

generated = "\n\n".join(project_links)

updated = (
    before
    + start
    + "\n\n"
    + generated
    + "\n\n"
    + end
    + after
)

readme.write_text(
    updated, encoding="utf-8"
)

print(
    f"Successfully generated "
    f"{len(projects)} winter project cards."
)
