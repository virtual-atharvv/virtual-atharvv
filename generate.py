#!/usr/bin/env python3
"""Draws the profile's SVG cards (light + dark) from live GitHub data."""
import base64, json, os, urllib.request
from html import escape

USER = os.getenv("GH_USER", "virtual-atharvv")
D, B, M = "Fraunces,Georgia,serif", "Inter,Helvetica,sans-serif", "'Plex Mono',monospace"
FACES = [("Fraunces", "fraunces-latin-600"), ("Inter", "inter-latin-400"), ("Plex Mono", "ibm-plex-mono-latin-400")]
THEMES = {
    "light": dict(tile="#f1e8d3", edge="#cdb98e", ink="#14110e", sub="#5f5443", accent="#6b1f24", ok="#2f6f61"),
    "dark": dict(tile="#14110e", edge="#4a3d29", ink="#e9dec4", sub="#a99d85", accent="#c2a05f", ok="#5fb39b"),
}
PROJECTS = [  # slug, name, line 1, line 2, status (keep it true)
    ("tableflow", "TableFlow", "Scan, order, split the bill.", "Open-source restaurant QR ordering.", "Built. Live verification pending."),
    ("shadowchat", "ShadowChat", "Messaging for your circle.", "React, Socket.IO, Node.js.", "End-to-end encryption: on the roadmap."),
    ("signbridge", "SignBridge", "Indian Sign Language to speech.", "Pose recognition + grammar correction.", "College project, in progress."),
    ("caruse", "car-use", "An agent harness for OBD-II.", "A friend’s open-source project.", "Contributor."),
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

def text(x, y, s, size, fill, font=B, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{escape(str(s))}</text>'

def rect(x, y, w, h, c):
    return f'<rect x="{x+1}" y="{y+1}" width="{w-2}" height="{h-2}" rx="6" fill="{c["tile"]}" stroke="{c["edge"]}" stroke-width="1.5"/>'

def save(name, theme, w, h, body):
    css = ""
    for family, file in FACES:
        if family in body:
            data = base64.b64encode(open(f"fonts/{file}-normal.woff2", "rb").read()).decode()
            css += f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    with open(f"assets/{name}-{theme}.svg", "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{css}</style>{body}</svg>')

def hero(t, c):
    mid = 'text-anchor="middle"'
    save("hero", t, 1000, 320, rect(0, 0, 1000, 320, c)
         + text(500, 130, "Atharv Maurya", 80, c["ink"], D, mid)
         + text(500, 186, "Just a Tech | Obsessed with virtual world", 29, c["accent"], D, mid)
         + f'<path d="M420 214H580" stroke="{c["edge"]}" stroke-width="2"/>'
         + text(500, 250, "Adversarial intelligence: testing what systems claim against what they do.", 18, c["sub"], B, mid)
         + text(500, 280, "B.Tech CSE (AI & ML), third year. Lucknow, India.", 18, c["sub"], B, mid))

def bento(t, c, d):
    repos = d and d["repositories"]
    stats = [(d["contributionsCollection"]["contributionCalendar"]["totalContributions"] if d else "—", "contributions this past year"),
             (repos["totalCount"] if d else "—", "public repositories"),
             (sum(r["stargazerCount"] for r in repos["nodes"]) if d else "—", "stars earned")]
    b = ""
    for i, (val, label) in enumerate(stats):
        x = i * 338
        b += rect(x, 0, 324, 150, c) + text(x + 28, 82, val, 52, c["ink"], D) + text(x + 28, 118, label, 16, c["sub"])
    sizes = {}
    for r in (repos["nodes"] if d else []):
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:4]
    line = "   /   ".join(f"{n} {round(100 * v / total)}%" for n, v in top) or "appears after the first Action run"
    b += rect(0, 164, 1000, 90, c) + text(28, 198, "Languages, by code size", 15, c["sub"]) + text(28, 232, line, 18, c["ink"], M)
    save("bento", t, 1000, 254, b)

def card(t, c, slug, name, l1, l2, status):
    save(slug, t, 490, 230, rect(0, 0, 490, 230, c) + text(32, 64, name, 34, c["ink"], D)
         + text(32, 106, l1, 18, c["ink"]) + text(32, 134, l2, 16, c["sub"])
         + f'<path d="M32 160H458" stroke="{c["edge"]}" stroke-dasharray="4 4"/>'
         + text(32, 196, status, 14, c["ok"], M))

if __name__ == "__main__":
    data = fetch()
    os.makedirs("assets", exist_ok=True)
    for theme, colors in THEMES.items():
        hero(theme, colors)
        bento(theme, colors, data)
        for p in PROJECTS:
            card(theme, colors, *p)
