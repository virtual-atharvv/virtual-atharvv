#!/usr/bin/env python3
"""Draws the profile's SVG cards (light + dark) from live GitHub data."""
import base64, json, os, urllib.request
from html import escape

USER = os.getenv("GH_USER", "virtual-atharvv")
BG, BAR, EDGE, FG, DIM = "#0b0f14", "#151b23", "#263241", "#d6e2f0", "#8494a7"
GREEN, BLUE, AMBER, RED = "#4ae168", "#4c8dff", "#ffb454", "#ff6b6b"
PROJECTS = [  # slug, name, claim, finding (keep it true), colour
    ("tableflow", "TableFlow", "scan, order, split the bill", "[PENDING] built; live verification pending", AMBER),
    ("shadowchat", "ShadowChat", "messaging for your circle", "[TODO] end-to-end encryption on roadmap", RED),
    ("signbridge", "SignBridge", "Indian Sign Language to speech", "[WIP] college project, in progress", AMBER),
    ("caruse", "car-use", "agent harness for OBD-II", "[CONTRIB] a friend's open-source project", GREEN),
]

QUERY = """query($u:String!){user(login:$u){followers{totalCount}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
nodes{stargazerCount languages(first:8){edges{size node{name}}}}}
contributionsCollection{contributionCalendar{totalContributions
weeks{contributionDays{contributionCount}}}}}}"""

def fetch():
    token = os.getenv("GH_TOKEN")
    if not token:
        return None  # show dashes, never invented numbers
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        {"Authorization": f"bearer {token}"})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors"):
        raise SystemExit(res["errors"])  # keep the last good cards
    return res["data"]["user"]

def text(x, y, s, fill=FG, size=16, extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {extra}>{escape(str(s))}</text>'

def window(name, w, h, title, body):
    font = base64.b64encode(open("fonts/ibm-plex-mono-latin-400-normal.woff2", "rb").read()).decode()
    css = (f"@font-face{{font-family:P;src:url(data:font/woff2;base64,{font})}}text{{font-family:P,monospace}}"
           ".t{animation:t .6s steps(30) both}@keyframes t{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}"
           ".c{animation:c 1s steps(1) infinite}@keyframes c{50%{opacity:0}}"
           "@media(prefers-reduced-motion:reduce){.t,.c{animation:none}}")
    dots = "".join(f'<circle cx="{w - 24 - i * 20}" cy="20" r="5" fill="{c}"/>' for i, c in enumerate((RED, AMBER, GREEN)))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{css}</style>'
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="{BG}" stroke="{EDGE}"/>'
           f'<path d="M1 40H{w-1}" stroke="{EDGE}"/>' + dots + text(20, 26, title, DIM, 14) + body + "</svg>")
    open(f"assets/{name}.svg", "w", encoding="utf-8").write(svg)

def hero():
    rows = [(80, "┌──(atharv㉿kali)-[~]", BLUE, 18), (108, "└─$ whoami", GREEN, 18), (152, "Atharv Maurya", FG, 38),
            (192, "└─$ cat motto.txt", GREEN, 18), (226, "Just a Tech | Obsessed with virtual world", FG, 24),
            (266, "└─$ ./audit --claims --reality", GREEN, 18), (298, "testing what systems claim against what they actually do", DIM, 18)]
    body = "".join(f'<g class="t" style="animation-delay:{i * .6}s">{text(32, y, s, c, n)}</g>' for i, (y, s, c, n) in enumerate(rows))
    body += f'<rect class="c" x="32" y="316" width="11" height="20" fill="{GREEN}"/>'
    window("hero", 1000, 356, "atharv@kali: ~", body)

def stats(d):
    repos = d and d["repositories"]
    rows = [("contributions/yr", d["contributionsCollection"]["contributionCalendar"]["totalContributions"] if d else "--"),
            ("public repos", repos["totalCount"] if d else "--"),
            ("stars", sum(r["stargazerCount"] for r in repos["nodes"]) if d else "--"),
            ("degree", "B.Tech CSE (AI & ML)"), ("base", "Lucknow, IN")]
    b = "".join(text(32, 80 + i * 32, k, GREEN) + text(220, 80 + i * 32, v) for i, (k, v) in enumerate(rows))
    sizes = {}
    for r in (repos["nodes"] if d else []):
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(sizes.values()) or 1
    b += text(520, 80, "languages by code size", BLUE)
    for i, (n, v) in enumerate(sorted(sizes.items(), key=lambda kv: -kv[1])[:4]):
        y = 112 + i * 32
        b += text(520, y, n[:13]) + f'<rect x="660" y="{y-12}" width="240" height="12" fill="{BAR}"/><rect x="660" y="{y-12}" width="{240*v/total:.0f}" height="12" fill="{GREEN}"/>' + text(916, y, f"{100*v/total:.0f}%", DIM)
    if not sizes:
        b += text(520, 112, "waiting for first Action run", DIM)
    window("stats", 1000, 240, "neofetch", b)

def card(slug, name, claim, finding, colour):
    window(slug, 490, 180, f"~/case-files/{slug}", text(24, 82, name, FG, 28)
           + text(24, 118, "claim:   " + claim, DIM, 14) + text(24, 150, finding, colour, 15))

if __name__ == "__main__":
    data = fetch()
    os.makedirs("assets", exist_ok=True)
    hero()
    stats(data)
    for p in PROJECTS:
        card(*p)
