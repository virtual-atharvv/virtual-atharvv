#!/usr/bin/env python3
"""Draws the profile's SVG cards (light + dark) from live GitHub data."""
import base64, json, os, random, urllib.request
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
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){totalCount
nodes{name stargazerCount languages(first:8){edges{size node{name}}}}}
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
           ".rain{animation:fall linear infinite}@keyframes fall{from{transform:translateY(-300px)}to{transform:translateY(420px)}}"
           ".petal{animation:p 11s linear infinite}@keyframes p{from{transform:translate(0,30px)}to{transform:translate(-140px,460px)}}"
           ".blink{animation:k 4s infinite;transform-box:fill-box;transform-origin:center}@keyframes k{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}"
           ".bob{animation:b 3s ease-in-out infinite}@keyframes b{50%{transform:translateY(-6px)}}"
           ".glitch{animation:g 3s steps(1) infinite}@keyframes g{0%,100%{transform:translate(3px,0)}90%{transform:translate(-5px,1px)}95%{transform:translate(7px,-1px)}}"
           "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    dots = "".join(f'<circle cx="{w - 24 - i * 20}" cy="20" r="5" fill="{c}"/>' for i, c in enumerate((RED, AMBER, GREEN)))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{css}</style>'
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="{BG}" stroke="{EDGE}"/>'
           f'<path d="M1 40H{w-1}" stroke="{EDGE}"/>' + dots + text(20, 26, title, DIM, 14) + body + "</svg>")
    open(f"assets/{name}.svg", "w", encoding="utf-8").write(svg)

PINK, VIOLET = "#ff4fa3", "#7c5cff"

def activity(d):
    if not d:
        return [0] * 7, 0, 0
    days = [x["contributionCount"] for w in d["contributionsCollection"]["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    streak = 0
    for n in reversed(days if days[-1] else days[:-1]):
        if not n:
            break
        streak += 1
    return days[-7:], sum(days[-7:]), streak

def mood(d):
    if not d:
        return "booting", BLUE
    week = activity(d)[1]
    return ("sleeping", DIM) if not week else ("focused", GREEN) if week < 15 else ("overclock", PINK)

def mascot(state, glow):
    """Original character. Mood follows the last 7 days of real contributions."""
    if state == "sleeping":
        eyes = '<path d="M72 130q12 10 24 0M128 130q12 10 24 0" fill="none" stroke="#1a1a2e" stroke-width="4"/>' + text(186, 56, "zZz", DIM, 22)
    else:
        eyes = '<g class="blink">' + "".join(
            f'<ellipse cx="{x}" cy="130" rx="13" ry="17" fill="#1a1a2e"/><ellipse cx="{x}" cy="133" rx="9" ry="12" fill="{glow}"/>'
            f'<circle cx="{x+4}" cy="123" r="5" fill="#fff"/><circle cx="{x-4}" cy="139" r="2" fill="#fff"/>' for x in (84, 140)) + "</g>"
    return (f'<g class="bob"><path d="M42 150Q30 40 112 36Q194 40 182 150L196 210Q112 240 28 210Z" fill="#4a35a8"/>'
            f'<path d="M30 330Q34 215 112 205Q190 215 194 330Z" fill="#1c2333" stroke="{glow}" stroke-width="2"/>'
            '<path d="M58 100Q58 70 112 68Q166 70 166 100V135Q160 185 112 196Q64 185 58 135Z" fill="#f7d9c4"/>' + eyes +
            '<g fill="#ff8fab" opacity=".6"><ellipse cx="72" cy="157" rx="10" ry="4"/><ellipse cx="152" cy="157" rx="10" ry="4"/></g>'
            '<path d="M103 169q9 8 18 0" fill="none" stroke="#7a3b4a" stroke-width="3"/>'
            f'<path d="M52 128Q44 52 112 46Q180 52 172 128L158 88L146 116L130 82L112 112L100 80L78 115L70 90Z" fill="{VIOLET}"/>'
            f'<path d="M48 122Q44 30 112 30Q180 30 176 122" fill="none" stroke="{PINK}" stroke-width="9"/>'
            f'<g fill="{PINK}"><rect x="34" y="108" width="24" height="48" rx="11"/><rect x="166" y="108" width="24" height="48" rx="11"/></g>'
            f'<path d="M52 330L64 250H160L172 330Z" fill="{BG}" stroke="{glow}" stroke-width="2"/>'
            + text(112, 300, ">_", glow, 30, 'text-anchor="middle"') + "</g>")

def hero(d):
    rnd = random.Random(7)
    rain = ""
    for x in range(20, 1000, 42):
        glyphs = "".join(text(x, 60 + i * 20, rnd.choice("アイウエオカキクケコサシスセソ01"), GREEN, 14) for i in range(rnd.randint(5, 12)))
        rain += f'<g class="rain" opacity=".14" style="animation-duration:{rnd.uniform(5, 11):.1f}s;animation-delay:-{rnd.uniform(0, 9):.1f}s">{glyphs}</g>'
    petals = "".join(f'<g class="petal" style="animation-delay:-{i * 1.3:.1f}s"><ellipse cx="{rnd.randint(150, 1080)}" cy="0" rx="7" ry="4" fill="#ffb7d5" opacity=".7"/></g>' for i in range(9))
    body = f'<clipPath id="b"><rect x="2" y="41" width="996" height="381"/></clipPath><g clip-path="url(#b)">{rain}{petals}</g>'
    body += '<g class="glitch">' + text(29, 162, "Atharv Maurya", RED, 44) + text(35, 162, "Atharv Maurya", BLUE, 44) + "</g>" + text(32, 162, "Atharv Maurya", FG, 44)
    rows = [(84, "┌──(atharv㉿kali)-[~]", BLUE, 18), (112, "└─$ whoami", GREEN, 18),
            (210, "└─$ cat motto.txt", GREEN, 18), (248, "Just a Tech | Obsessed with virtual world", PINK, 24),
            (300, "└─$ ./audit --claims --reality", GREEN, 18), (334, "testing what systems claim against what they actually do", DIM, 18)]
    body += "".join(f'<g class="t" style="animation-delay:{i * .6}s">{text(32, y, s, c, n)}</g>' for i, (y, s, c, n) in enumerate(rows))
    state, glow = mood(d)
    body += f'<rect class="c" x="32" y="358" width="11" height="20" fill="{GREEN}"/><g transform="translate(760 60)">{mascot(state, glow)}</g>'
    body += text(872, 410, f"状態: {state}", glow, 16, 'text-anchor="middle"')
    window("hero", 1000, 424, "atharv@kali: ~  ハッカー", body)

def stats(d):
    week, total7, streak = activity(d)
    repos = d and d["repositories"]
    xp = d["contributionsCollection"]["contributionCalendar"]["totalContributions"] if d else 0
    lv = int(xp ** .5)
    nodes = repos["nodes"] if d else []
    latest = next((r["name"] for r in nodes if r["name"] != USER), "--")
    b = text(32, 100, f"LV {lv if d else '--'}", PINK, 48) + text(32, 130, f"XP {xp} / next LV at {(lv + 1) ** 2}" if d else "XP --", DIM, 14)
    b += f'<rect x="32" y="142" width="260" height="12" fill="{BAR}"/><rect x="32" y="142" width="{260 * (xp - lv * lv) / (2 * lv + 1):.0f}" height="12" fill="{PINK}"/>'
    b += text(32, 190, f"public repos: {repos['totalCount'] if d else '--'}") + text(32, 218, f"stars: {sum(r['stargazerCount'] for r in nodes) if d else '--'}")
    b += text(340, 76, f"last 7 days: {total7 if d else '--'} contributions", BLUE, 14)
    for i, n in enumerate(week):
        h = 4 + 76 * n / (max(week) or 1)
        b += f'<rect x="{340 + i * 34}" y="{172 - h:.0f}" width="24" height="{h:.0f}" rx="3" fill="{VIOLET}"/>'
    b += text(340, 204, f"streak: {streak if d else '--'} days", GREEN) + text(340, 232, f"latest mission: {latest[:20]}", FG, 14)
    sizes = {}
    for r in nodes:
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    whole = sum(sizes.values()) or 1
    b += text(660, 76, "skills by code size", BLUE, 14)
    for i, (n, v) in enumerate(sorted(sizes.items(), key=lambda kv: -kv[1])[:4]):
        y = 104 + i * 38
        b += text(660, y, f"{n}  {100 * v / whole:.0f}%", FG, 14) + f'<rect x="660" y="{y + 8}" width="300" height="8" fill="{BAR}"/><rect x="660" y="{y + 8}" width="{300 * v / whole:.0f}" height="8" fill="{GREEN}"/>'
    window("stats", 1000, 254, "PLAYER STATUS  任務ログ", b)

def card(slug, name, claim, finding, colour):
    window(slug, 490, 180, f"~/missions/{slug}", text(24, 82, name, FG, 28)
           + text(24, 118, "claim:   " + claim, DIM, 14) + text(24, 150, finding, colour, 15))

if __name__ == "__main__":
    data = fetch()
    os.makedirs("assets", exist_ok=True)
    hero(data)
    stats(data)
    for p in PROJECTS:
        card(*p)
