"""Refresh public project metadata; preserve checked-in artwork on API failure."""
import datetime, html, json, os, pathlib, re, urllib.request
import xml.etree.ElementTree as ET

PROJECTS = ["ArenaSync", "PortPeek", "CampusKit", "LifeOS", "student-connect"]
def api(path):
    request = urllib.request.Request("https://api.github.com" + path, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json", "User-Agent": "B1ruu-profile"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)

pending = {}
for project in PROJECTS:
    info = api("/repos/B1ruu/" + project)
    releases = api("/repos/B1ruu/" + project + "/releases?per_page=1")
    version = releases[0]["tag_name"] if releases else ""
    status = ("Pre-release" if releases[0]["prerelease"] else "Release") if releases else ""
    path = pathlib.Path("assets/archive-" + project.lower() + "-v2.svg")
    svg = re.sub(r'<!-- metadata:start -->.*?<!-- metadata:end -->', "", path.read_text(), flags=re.S)
    root = ET.fromstring(svg)
    height = int(root.attrib["height"])
    width = int(root.attrib["width"])
    line = f'Stars {info["stargazers_count"]} · Forks {info["forks_count"]}'
    if version and len(version) <= 18:
        line += " · " + status + " " + version
    line = html.escape(line)
    metadata = f'<!-- metadata:start --><text x="20" y="{height-10}" font-family="monospace" font-size="9" fill="#b4c1df">{line}</text><!-- metadata:end -->'
    svg = svg.replace("</svg>", metadata + "</svg>")
    ET.fromstring(svg)
    pending[path] = svg
for path, svg in pending.items():
    path.write_text(svg, encoding="utf-8")
