#!/usr/bin/env python3
"""
Generate 1-bit monochrome pixel SVGs (light & dark) for github.com/isaleafa.
Zero external dependencies (Python stdlib only).
"""
import html
import json
import os
import urllib.request
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

USER = os.environ.get("GITHUB_USER", "isaleafa")
PLACE = os.environ.get("WEATHER_PLACE", "Shanghai")
LAT = os.environ.get("WEATHER_LAT", "31.23")
LON = os.environ.get("WEATHER_LON", "121.47")
FORCE_WEATHER = os.environ.get("FORCE_WEATHER", "").strip().lower()

AVATAR_ROWS = [
  "................................................................",
  "................................................................",
  "................................................................",
  "................................................................",
  "....................................####........................",
  "...................................###.##.......................",
  ".........................####.....##..###.......................",
  "........................##.###...##.####........................",
  "........................###..##..#####..........................",
  ".........................####.###...............................",
  "...........................######...............................",
  "........#......................##...............................",
  ".......###.................##########...........................",
  "........#...............####.#.#.#.#####........................",
  "......................####.###########.###......................",
  "....................##.#################.###...........#........",
  "...................#######################.##.........###.......",
  ".................###.##########################........#........",
  "................################################................",
  "...............##################################...............",
  "...............#######.....#########.....########...............",
  "..............#######..#################..########..............",
  ".............######################################.............",
  ".............######################################.............",
  "............########################################............",
  "............###.################################.###............",
  "............###.################################.###............",
  "...........####.###########.#####.###.##########.####...........",
  "...........###########.###...###...#...#.############...........",
  "...........##########...#.....#...........###########...........",
  "..........##...#####.......................######...##..........",
  "..........##...####..#######........#######.#####...##..........",
  "..........##.#.####.#.......#......#.......#.####.#.##..........",
  "..........##.#.####.#..####.#......#.####..#.####.#.##..........",
  "..........##.#.######..#.##.########.#.##..######.#.##..........",
  "..........##.#.######..####.#......#.####..######.#.##..........",
  "..........##.#.####.#..####.#......#.####..#.####.#.##..........",
  "..........##...####.#..####.#......#.####..#.####...##..........",
  "..........##...####.#.......#......#.......#.####...##..........",
  "...........######.##.#######........#######.##.######...........",
  "...........######.##........................##.######...........",
  "...................###.#.....#....#.....#.###...................",
  "....................##........####........##....................",
  ".....................###................###.....................",
  "......................###..............###......................",
  "........................####........####........................",
  "..........................############..........................",
  "...................##########################...................",
  "...................######..#........#..######...................",
  "..................########.#........#.########..................",
  ".................###########........###########.................",
  "................##.##.##.###........###.##.##.##................",
  "...............###########.##......##.###########...............",
  "..............############.###....###.############..............",
  ".............##.##.##.##.#..###..###..#.##.##.##.##.............",
  "............##############.##########.##############............",
  "...........###############.##########.###############...........",
  "..........##.##.##.##.##.#..##.##.##..#.##.##.##.##.##..........",
  ".........#################.##########.#################.........",
  "........##################.##########.##################........",
  ".......##.##.##.##.##.##.#..##.##.##..#.##.##.##.##.##.##.......",
  "......###################...########...###################......",
  "......###################...########...###################......",
  "......###.##.##.##.##.##.##.##.##.##.##.##.##.##.##.##.###......"
]

WALKER_F1 = [
  "...##..##...",
  "..#oo##oo#..",
  ".....##.....",
  "...######...",
  "..########..",
  ".#####ooo##.",
  ".####ooooo#.",
  ".####ooo#o#.",
  ".#####oooo#.",
  "..######oo..",
  "..#######...",
  ".#########..",
  ".#########..",
  "..#######...",
  "...#####....",
  "...#...#....",
  "..##...##..."
]

WALKER_F2 = [
  "...##..##...",
  "..#oo##oo#..",
  ".....##.....",
  "...######...",
  "..########..",
  ".#####ooo##.",
  ".####ooooo#.",
  ".####ooo#o#.",
  ".#####oooo#.",
  "..######oo..",
  "..#######...",
  ".#########..",
  ".#########..",
  "..#######...",
  "...#####....",
  "....#.#.....",
  "....##.##..."
]

UMBRELLA = [
    ".......#.......",
    "...#########...",
    ".#############.",
    "###############",
    ".......#.......",
]

CLOUD_BIG = [
    "......######......",
    "....##oooooo##....",
    "...#oooooooooo#...",
    ".##oooooooooooo##.",
    "#oooooooooooooooo#",
    "#oooooooooooooooo#",
    ".################.",
]

CLOUD_SMALL = [
    "...####...",
    ".##oooo##.",
    "#oooooooo#",
    ".########.",
]

STAR_SM = [
    ".#.",
    "###",
    ".#.",
]


def fetch_json(url, headers=None, timeout=10):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "isaleafa-1bit-profile"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_weather():
    if FORCE_WEATHER:
        mapping = {
            "rain": (14, "rain", True, True),
            "snow": (-1, "snow", True, True),
            "storm": (19, "storm", True, True),
            "cloudy": (16, "cloudy", True, False),
            "clear-night": (9, "clear night", False, False),
            "clear": (18, "clear", True, False),
        }
        temp, label, is_day, wet = mapping.get(FORCE_WEATHER, (15, FORCE_WEATHER, True, False))
        return {"temp": temp, "label": label, "kind": FORCE_WEATHER, "is_day": is_day, "wet": wet}

    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}"
        f"&current=temperature_2m,weather_code,is_day&timezone=Asia%2FShanghai"
    )
    try:
        data = fetch_json(url)
        cur = data.get("current", {})
        temp = round(float(cur.get("temperature_2m", 15)))
        code = int(cur.get("weather_code", 0))
        is_day = bool(cur.get("is_day", 1))
        if code in (95, 96, 99):
            kind, label, wet = "storm", "thunderstorm", True
        elif code in (71, 73, 75, 77, 85, 86):
            kind, label, wet = "snow", "snow", True
        elif code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
            kind, label, wet = "rain", "rain", True
        elif code in (45, 48):
            kind, label, wet = "cloudy", "foggy", False
        elif code in (2, 3):
            kind, label, wet = "cloudy", "cloudy", False
        else:
            if is_day:
                kind, label, wet = "clear", "mostly clear", False
            else:
                kind, label, wet = "clear-night", "clear night", False
        return {"temp": temp, "label": label, "kind": kind, "is_day": is_day, "wet": wet}
    except Exception:
        return {"temp": 15, "label": "mostly clear", "kind": "clear", "is_day": True, "wet": False}


def get_github_stats():
    headers = {"User-Agent": "isaleafa-1bit-profile", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        u = fetch_json(f"https://api.github.com/users/{USER}", headers=headers)
        repos = fetch_json(
            f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner",
            headers=headers,
        )
        own = [r for r in repos if not r.get("fork")]
        stars = sum(int(r.get("stargazers_count", 0)) for r in own)
        langs = []
        seen = set()
        for r in sorted(own, key=lambda x: x.get("pushed_at", ""), reverse=True):
            lg = r.get("language")
            if lg and lg not in seen:
                seen.add(lg)
                langs.append(lg)
        return {
            "public_repos": len(own),
            "stars": stars,
            "langs": langs[:5] or ["Swift", "Python", "TypeScript", "Shell", "C"],
        }
    except Exception:
        return {"public_repos": 5, "stars": 0, "langs": ["Swift", "Python", "TypeScript", "Shell", "C"]}


def merge_bitmap_rects(rows, x0, y0, scale, ink_color, paper_color=None):
    """Merge horizontal runs into crisp SVG <rect> elements."""
    out = []
    for y, row in enumerate(rows):
        x = 0
        n = len(row)
        while x < n:
            ch = row[x]
            if ch not in ("#", "o") or (ch == "o" and not paper_color):
                x += 1
                continue
            start = x
            while x < n and row[x] == ch:
                x += 1
            fill = ink_color if ch == "#" else paper_color
            out.append(
                f'<rect x="{x0 + start * scale}" y="{y0 + y * scale}" '
                f'width="{(x - start) * scale}" height="{scale}" fill="{fill}"/>'
            )
    return "\n    ".join(out)


def render_sky_elements(kind, ink, paper):
    parts = []
    if kind in ("rain", "storm"):
        parts.append(f'<g class="cloud-slow">{merge_bitmap_rects(CLOUD_BIG, 686, 56, 3, ink, paper)}</g>')
        parts.append(f'<g class="cloud-fast">{merge_bitmap_rects(CLOUD_SMALL, 756, 82, 2, ink, paper)}</g>')
        drops = [
            (320, 198, 0.0), (370, 202, 0.35), (425, 196, 0.7), (480, 200, 0.2),
            (535, 196, 0.55), (590, 202, 0.85), (645, 198, 0.15), (700, 196, 0.5),
            (755, 200, 0.75), (795, 198, 0.3),
        ]
        for dx, dy, delay in drops:
            parts.append(
                f'<g class="drop" style="animation-delay: {delay}s">'
                f'<rect x="{dx}" y="{dy}" width="2" height="5" fill="{ink}"/>'
                f'<rect x="{dx - 2}" y="{dy + 5}" width="2" height="5" fill="{ink}"/>'
                f'</g>'
            )
    elif kind == "snow":
        parts.append(f'<g class="cloud-slow">{merge_bitmap_rects(CLOUD_BIG, 686, 56, 3, ink, paper)}</g>')
        flakes = [
            (325, 198, 0.0), (390, 194, 0.6), (455, 200, 1.2), (520, 196, 0.3),
            (585, 202, 0.9), (650, 194, 1.5), (715, 200, 0.45), (780, 196, 1.1),
        ]
        for fx, fy, delay in flakes:
            parts.append(
                f'<rect class="flake" style="animation-delay: {delay}s" '
                f'x="{fx}" y="{fy}" width="4" height="4" fill="{ink}"/>'
            )
    elif kind == "clear-night":
        stars = [(655, 62, 0.0), (705, 84, 0.8), (740, 58, 0.4), (360, 206, 1.2), (510, 200, 0.6), (675, 208, 1.0)]
        for sx, sy, delay in stars:
            parts.append(f'<g class="star" style="animation-delay: {delay}s">{merge_bitmap_rects(STAR_SM, sx, sy, 2, ink)}</g>')
        moon = [
            "...####.",
            "..##....",
            ".##.....",
            "##......",
            "##......",
            ".##....#",
            "..##..##",
            "...####.",
        ]
        parts.append(f'<g>{merge_bitmap_rects(moon, 772, 56, 3, ink)}</g>')
    else:
        parts.append(f'<g class="cloud-slow">{merge_bitmap_rects(CLOUD_BIG, 676, 62, 3, ink, paper)}</g>')
        parts.append(f'<g class="cloud-fast">{merge_bitmap_rects(CLOUD_SMALL, 742, 92, 2, ink, paper)}</g>')
        if kind == "clear":
            sun = [
                "....#....",
                ".#.....#.",
                "...###...",
                "..#ooo#..",
                "#.ooooo.#",
                "..#ooo#..",
                "...###...",
                ".#.....#.",
                "....#....",
            ]
            parts.append(f'<g class="star">{merge_bitmap_rects(sun, 774, 54, 3, ink, paper)}</g>')
    return "\n    ".join(parts)


def render_hero(theme, weather, updated_str):
    if theme == "light":
        paper, ink, soft, muted = "#ffffff", "#111111", "#3a3a3a", "#666666"
    else:
        paper, ink, soft, muted = "#0e0e0e", "#f0f0f0", "#cccccc", "#969696"

    av_svg = merge_bitmap_rects(AVATAR_ROWS, 52, 104, 3, ink)
    w_f1 = merge_bitmap_rects(WALKER_F1, 0, 0, 3, ink, paper)
    w_f2 = merge_bitmap_rects(WALKER_F2, 0, 0, 3, ink, paper)
    umb = merge_bitmap_rects(UMBRELLA, -6, -15, 3, ink, paper) if weather["wet"] else ""
    sky = render_sky_elements(weather["kind"], ink, paper)
    weather_badge = html.escape(f"{PLACE.upper()} · {weather['temp']}°C · {weather['label'].upper()}")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="328" viewBox="0 0 860 328" role="img" aria-label="isaleafa 1-bit pixel personal homepage banner">
  <defs>
    <pattern id="dither-{theme}" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect x="0" y="0" width="2" height="2" fill="{ink}" />
      <rect x="2" y="2" width="2" height="2" fill="{ink}" />
    </pattern>
    <clipPath id="stage-clip-{theme}">
      <rect x="292" y="48" width="526" height="250" />
    </clipPath>
  </defs>
  <style>
    .mono {{ font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, 'PingFang SC', 'Hiragino Sans GB', monospace; }}
    .bar-txt {{ font-size: 12px; font-weight: 700; letter-spacing: 1.5px; }}
    .eyebrow {{ font-size: 11px; font-weight: 700; letter-spacing: 1.6px; }}
    .title {{ font-size: 34px; font-weight: 800; letter-spacing: -0.5px; }}
    .sub {{ font-size: 13.5px; font-weight: 400; }}
    .meta {{ font-size: 11px; font-weight: 600; letter-spacing: 1px; }}
    .blink {{ animation: blink 1.1s steps(1) infinite; }}
    .walker-track {{ animation: stroll 16s linear infinite; }}
    .wf1 {{ animation: step1 0.55s steps(1) infinite; }}
    .wf2 {{ animation: step2 0.55s steps(1) infinite; }}
    .cloud-slow {{ animation: drift1 18s ease-in-out infinite alternate; }}
    .cloud-fast {{ animation: drift2 13s ease-in-out infinite alternate; }}
    .drop {{ animation: fall 1.0s linear infinite; }}
    .flake {{ animation: snow 2.2s linear infinite; }}
    .star {{ animation: twinkle 2.2s steps(1) infinite; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes step1 {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes step2 {{ 0%, 49% {{ opacity: 0; }} 50%, 100% {{ opacity: 1; }} }}
    @keyframes stroll {{
      0% {{ transform: translate(346px, 232px); }}
      46% {{ transform: translate(722px, 232px); }}
      50% {{ transform: translate(722px, 232px) scaleX(-1); }}
      96% {{ transform: translate(346px, 232px) scaleX(-1); }}
      100% {{ transform: translate(346px, 232px); }}
    }}
    @keyframes drift1 {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-22px); }} }}
    @keyframes drift2 {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(16px); }} }}
    @keyframes fall {{ 0% {{ transform: translate(0, 0); opacity: 1; }} 100% {{ transform: translate(-14px, 84px); opacity: 0; }} }}
    @keyframes snow {{ 0% {{ transform: translate(0, 0); opacity: 1; }} 100% {{ transform: translate(10px, 84px); opacity: 0; }} }}
    @keyframes twinkle {{ 0%, 60% {{ opacity: 1; }} 61%, 100% {{ opacity: 0.25; }} }}
  </style>

  <!-- Outer 1-bit frame + hard offset shadow -->
  <rect x="14" y="14" width="836" height="304" fill="{ink}" />
  <rect x="6" y="6" width="836" height="304" fill="{paper}" stroke="{ink}" stroke-width="3" />

  <!-- Top Macintosh-style inverted header bar -->
  <rect x="6" y="6" width="836" height="34" fill="{ink}" />
  <rect x="20" y="18" width="10" height="10" fill="{paper}" />
  <text x="38" y="28" fill="{paper}" class="mono bar-txt">ISALEAFA.LOC.CC</text>
  <rect x="178" y="16" width="7" height="14" fill="{paper}" class="blink" />
  <text x="826" y="28" text-anchor="end" fill="{paper}" class="mono bar-txt">{weather_badge}</text>

  <!-- Left: LEAF.SYS 1-bit pixel portrait card -->
  <rect x="44" y="70" width="212" height="226" fill="{ink}" />
  <rect x="38" y="64" width="212" height="226" fill="{paper}" stroke="{ink}" stroke-width="2.5" />
  <rect x="38" y="64" width="212" height="28" fill="{ink}" />
  <text x="50" y="83" fill="{paper}" class="mono bar-txt">LEAF.SYS</text>
  <rect x="228" y="74" width="8" height="8" fill="{paper}" class="blink" />
  <g shape-rendering="crispEdges">
    {av_svg}
  </g>

  <!-- Right: Hero headline + intro -->
  <rect x="292" y="68" width="10" height="10" fill="{ink}" />
  <text x="310" y="77" fill="{muted}" class="mono eyebrow">A 1-BIT PERSONAL INDEX</text>
  <text x="292" y="122" fill="{ink}" class="mono title">Hi, I&apos;m isaleafa.</text>
  <text x="292" y="152" fill="{soft}" class="mono sub">折腾 Swift / Python / TypeScript、AI 工具与复古像素小实验。</text>
  <text x="292" y="176" fill="{soft}" class="mono sub">没有花里胡哨，只有黑白像素、实时天气和一些个人记录。</text>

  <!-- Live pixel sky & animated walking sprout stage -->
  <g clip-path="url(#stage-clip-{theme})" shape-rendering="crispEdges">
    {sky}
    <!-- Timeline baseline + year ticks -->
    <line x1="292" y1="283" x2="814" y2="283" stroke="{ink}" stroke-width="2.5" />
    <line x1="320" y1="277" x2="320" y2="283" stroke="{ink}" stroke-width="2" />
    <line x1="470" y1="277" x2="470" y2="283" stroke="{ink}" stroke-width="2" />
    <line x1="620" y1="277" x2="620" y2="283" stroke="{ink}" stroke-width="2" />
    <line x1="770" y1="277" x2="770" y2="283" stroke="{ink}" stroke-width="2" />

    <!-- Animated pixel walker -->
    <g class="walker-track">
      <g class="wf1">{w_f1}</g>
      <g class="wf2">{w_f2}</g>
      {umb}
    </g>
  </g>

  <!-- Subtle dither bar & timeline caption -->
  <rect x="292" y="290" width="522" height="6" fill="url(#dither-{theme})" />
  <text x="292" y="274" fill="{muted}" class="mono meta">2022</text>
  <text x="770" y="274" fill="{muted}" class="mono meta">NOW</text>
</svg>
"""


def render_now(theme, weather, stats, updated_str):
    if theme == "light":
        paper, ink, soft, muted = "#ffffff", "#111111", "#3a3a3a", "#666666"
    else:
        paper, ink, soft, muted = "#0e0e0e", "#f0f0f0", "#cccccc", "#969696"

    rows = [
        ("BUILDING", "AI Intelligence Platform (Private) · isaleafa.loc.cc · Vitals"),
        ("TINKERING", "MCP / Agent 编排、personal-ai-inbox 与复古像素小实验"),
        ("STACK", " · ".join(stats["langs"])),
        ("WEATHER", f"{PLACE} · {weather['temp']}°C, {weather['label']} (auto-updated)"),
    ]

    row_svg = []
    y = 74
    for idx, (k, v) in enumerate(rows):
        if idx > 0:
            row_svg.append(f'<line x1="26" y1="{y - 22}" x2="624" y2="{y - 22}" stroke="{muted}" stroke-width="1" stroke-dasharray="3 3" />')
        row_svg.append(f'<text x="26" y="{y}" fill="{muted}" class="mono key">{html.escape(k)}</text>')
        row_svg.append(f'<text x="128" y="{y}" fill="{ink}" class="mono val">{html.escape(v)}</text>')
        y += 38

    repos_num = str(stats["public_repos"])
    stars_num = str(stats["stars"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="226" viewBox="0 0 860 226" role="img" aria-label="isaleafa Now status card and GitHub stats">
  <style>
    .mono {{ font-family: ui-monospace, 'SFMono-Regular', Menlo, Consolas, 'PingFang SC', 'Hiragino Sans GB', monospace; }}
    .bar-txt {{ font-size: 12px; font-weight: 700; letter-spacing: 1.5px; }}
    .key {{ font-size: 11px; font-weight: 700; letter-spacing: 1.2px; }}
    .val {{ font-size: 12.5px; font-weight: 400; }}
    .big {{ font-size: 36px; font-weight: 800; }}
    .tiny {{ font-size: 10.5px; font-weight: 700; letter-spacing: 1px; }}
  </style>

  <!-- Outer frame + hard offset shadow -->
  <rect x="14" y="14" width="836" height="202" fill="{ink}" />
  <rect x="6" y="6" width="836" height="202" fill="{paper}" stroke="{ink}" stroke-width="3" />

  <!-- Header bar -->
  <rect x="6" y="6" width="836" height="32" fill="{ink}" />
  <text x="26" y="27" fill="{paper}" class="mono bar-txt">NOW</text>
  <text x="826" y="27" text-anchor="end" fill="{paper}" class="mono bar-txt">UPDATED {html.escape(updated_str)}</text>

  <!-- Left: Now facts -->
  {chr(10).join("  " + line for line in row_svg)}

  <!-- Vertical divider -->
  <line x1="646" y1="38" x2="646" y2="208" stroke="{ink}" stroke-width="2.5" />

  <!-- Right: 1-bit GitHub tally panel -->
  <text x="668" y="68" fill="{muted}" class="mono tiny">ORIGINAL REPOS</text>
  <text x="668" y="108" fill="{ink}" class="mono big">{repos_num}</text>

  <line x1="646" y1="126" x2="842" y2="126" stroke="{ink}" stroke-width="2" />

  <text x="668" y="152" fill="{muted}" class="mono tiny">STATUS</text>
  <rect x="668" y="164" width="146" height="26" fill="{ink}" />
  <text x="741" y="182" text-anchor="middle" fill="{paper}" class="mono tiny">PLAYING FOR FUN</text>
</svg>
"""


def main():
    weather = get_weather()
    stats = get_github_stats()
    tz_cn = timezone(timedelta(hours=8))
    updated_str = datetime.now(tz_cn).strftime("%Y-%m-%d %H:%M CST")

    for theme in ("light", "dark"):
        with open(os.path.join(ASSETS, f"hero-{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(render_hero(theme, weather, updated_str))
        with open(os.path.join(ASSETS, f"now-{theme}.svg"), "w", encoding="utf-8") as f:
            f.write(render_now(theme, weather, stats, updated_str))

    print(f"Generated 4 SVGs | weather={weather} | stats={stats} | updated={updated_str}")


if __name__ == "__main__":
    main()
