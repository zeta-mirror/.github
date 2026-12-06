"""Animated pixel-art banner for ZETA MIRROR (1280x340 SVG, SMIL only, no external assets).

python3 gen.py out.svg   (macOS: uses Tahoma Bold for the pixel title)
"""
import random
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 340
OUT = sys.argv[1]
random.seed(11)
FONT = "/System/Library/Fonts/Supplemental/Tahoma Bold.ttf"
TXT = "'Pretendard', 'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', 'Segoe UI', sans-serif"


def runs(grid, pal, px, ox=0, oy=0):
    out = []
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            c = row[x]
            if c not in pal:
                x += 1
                continue
            x2 = x
            while x2 < len(row) and row[x2] == c:
                x2 += 1
            out.append(f'<rect x="{ox + x * px}" y="{oy + y * px}" width="{(x2 - x) * px}" height="{px}" fill="{pal[c]}"/>')
            x = x2
    return "".join(out)


def pixel_text(text, size, px, ox, oy, fill):
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = f.getbbox(text)
    im = Image.new("1", (r + 4, b + 4), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, 0), text, font=f, fill=1)
    grid = ["".join("#" if im.getpixel((x, y)) else "." for x in range(im.width)) for y in range(im.height)]
    return runs(grid, {"#": fill}, px, ox - l * px, oy - t * px), (r - l) * px, (b - t) * px


# ---------- sprites (12 x 15), facing right ----------
HEAD = [
    "....HHHH....",
    "...HHHHHH...",
    "...HHSSSS...",
    "...HSSSES...",
    "...HSSSSS...",
    "....SSSS....",
]
IDLE = HEAD + [
    "...GGGGG....",
    "..GGGGGGG...",
    "..SGGGGGS...",
    "...GGGGG....",
    "...PPPPP....",
    "...PP.PP....",
    "...PP.PP....",
    "...PP.PP....",
    "..KKK.KKK...",
]
WAVE_HEAD = [
    "....HHHH....",
    "...HHHHHH.S.",
    "...HHSSSS.S.",
    "...HSSSES.S.",
    "...HSSSSS.S.",
    "....SSSS.G..",
]
WAVE = WAVE_HEAD + [
    "...GGGGGG...",
    "..GGGGGG....",
    "..SGGGGG....",
    "...GGGGG....",
    "...PPPPP....",
    "...PP.PP....",
    "...PP.PP....",
    "...PP.PP....",
    "..KKK.KKK...",
]
WAVE2_HEAD = [
    "....HHHH.S..",
    "...HHHHHHS..",
    "...HHSSSSS..",
    "...HSSSESG..",
    "...HSSSSSG..",
    "....SSSS....",
]
WAVE2 = WAVE2_HEAD + WAVE[6:]

ME = {"H": "#2B1D14", "S": "#F2C39B", "E": "#1B1B1B", "G": "#ECECF1", "P": "#3A3F5C", "K": "#C4B5FD"}
AVATAR = {"H": "#7C3AED", "S": "#F5D0FE", "E": "#2E1065", "G": "#C084FC", "P": "#4C1D95", "K": "#FDE68A"}


def sprite(grid_frames, pal, px, x, y_feet, mirror=False, cycle="6s", wave_window=(0.18, 0.42)):
    """idle except during wave_window (fraction of cycle), where it alternates WAVE/WAVE2 every 1/16 of the cycle."""
    h = len(IDLE)
    w = 12 * px
    oy = y_feet - h * px
    a, b = wave_window
    # discrete keyframes: idle, then 4 alternations, then idle
    steps = 6
    span = (b - a) / steps
    keys = [0.0, a] + [round(a + span * i, 4) for i in range(1, steps)] + [b]
    seq_idle = ["1", "0"] + ["0"] * (steps - 1) + ["1"]
    seq_w1 = ["0", "1"] + ["0" if i % 2 else "1" for i in range(1, steps)] + ["0"]
    seq_w2 = ["0", "0"] + ["1" if i % 2 else "0" for i in range(1, steps)] + ["0"]
    kt = ";".join(str(k) for k in keys)
    parts = []
    for grid, seq in ((IDLE, seq_idle), (WAVE, seq_w1), (WAVE2, seq_w2)):
        parts.append(
            f'<g opacity="{seq[0]}">{runs(grid, pal, px, 0, 0)}'
            f'<animate attributeName="opacity" values="{";".join(seq)}" keyTimes="{kt}" calcMode="discrete" dur="{cycle}" repeatCount="indefinite"/></g>'
        )
    tf = f"translate({x + w} {oy}) scale(-1 1)" if mirror else f"translate({x} {oy})"
    # tiny idle bob
    return (
        f'<g transform="{tf}"><g>{"".join(parts)}'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -{px};0 0" keyTimes="0;0.5;1" calcMode="discrete" dur="1.6s" repeatCount="indefinite"/></g></g>'
    )


def pixel_ellipse(cx, cy, rx, ry, thick, px, frame_top, frame_bot):
    out = []
    glass = []
    x0, x1 = cx - rx - thick, cx + rx + thick
    y0, y1 = cy - ry - thick, cy + ry + thick
    for yy in range(y0, y1, px):
        for xx in range(x0, x1, px):
            mx, my = xx + px / 2, yy + px / 2
            d_in = ((mx - cx) / rx) ** 2 + ((my - cy) / ry) ** 2
            d_out = ((mx - cx) / (rx + thick)) ** 2 + ((my - cy) / (ry + thick)) ** 2
            if d_out <= 1 and d_in > 1:
                t = (yy - y0) / (y1 - y0)
                out.append((xx, yy, frame_top if t < 0.5 else frame_bot))
            elif d_in <= 1:
                glass.append((xx, yy))
    frame = "".join(f'<rect x="{x}" y="{y}" width="{px}" height="{px}" fill="{c}"/>' for x, y, c in out)
    # glass as row runs
    rows = {}
    for x, y in glass:
        rows.setdefault(y, []).append(x)
    g = "".join(f'<rect x="{min(xs)}" y="{y}" width="{max(xs) - min(xs) + px}" height="{px}"/>' for y, xs in rows.items())
    return frame, g


AVOID = [(350, 40, 1010, 270), (970, 20, 1260, 180), (20, 140, 170, 300)]


def sparkles(n, region):
    x0, y0, x1, y1 = region
    out = []
    made = 0
    while made < n:
        x = random.randrange(x0, x1) // 4 * 4
        y = random.randrange(y0, y1) // 4 * 4
        if any(a <= x <= c and b <= y <= d for a, b, c, d in AVOID):
            continue
        made += 1
        c = random.choice(["#C4B5FD", "#F5D0FE", "#FFFFFF"])
        d = random.uniform(1.6, 3.8)
        b = random.uniform(0, 3)
        big = random.random() < 0.35
        shape = (
            f'<rect x="{x}" y="{y - 4}" width="4" height="12" fill="{c}"/><rect x="{x - 4}" y="{y}" width="12" height="4" fill="{c}"/>'
            if big
            else f'<rect x="{x}" y="{y}" width="4" height="4" fill="{c}"/>'
        )
        out.append(
            f'<g opacity="0.15">{shape}<animate attributeName="opacity" values="0.1;0.9;0.1" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></g>'
        )
    return "".join(out)


def sparkles_free(n, region):
    global AVOID
    saved, AVOID = AVOID, []
    try:
        return sparkles(n, region)
    finally:
        AVOID = saved


def bubble(x, y, w, text, fill, color, show, cycle="6s"):
    """pixel speech bubble with tail at bottom-left, shown in [show[0], show[1]) of the cycle."""
    h = 34
    a, b = show
    body = (
        f'<rect x="{x + 4}" y="{y}" width="{w - 8}" height="{h}" fill="{fill}"/>'
        f'<rect x="{x}" y="{y + 4}" width="{w}" height="{h - 8}" fill="{fill}"/>'
        f'<rect x="{x + 14}" y="{y + h}" width="8" height="4" fill="{fill}"/>'
        f'<rect x="{x + 14}" y="{y + h + 4}" width="4" height="4" fill="{fill}"/>'
        f'<text x="{x + w / 2}" y="{y + 23}" text-anchor="middle" font-family="{TXT}" font-size="15" font-weight="700" fill="{color}" shape-rendering="auto">{text}</text>'
    )
    return (
        f'<g opacity="0">{body}'
        f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{a};{b}" calcMode="discrete" dur="{cycle}" repeatCount="indefinite"/></g>'
    )


def zbti_tiles(x, y):
    pairs = [("L", "F"), ("E", "P"), ("R", "T"), ("S", "K")]
    durs = [2.4, 3.2, 4.0, 5.6]
    tw, th, gap = 56, 68, 10
    out = [f'<text x="{x}" y="{y - 10}" font-family="{TXT}" font-size="13" font-weight="700" fill="#9A9AA6" letter-spacing="2">ZBTI · 4축 16유형</text>']
    for i, ((a, b), d) in enumerate(zip(pairs, durs)):
        tx = x + i * (tw + gap)
        out.append(f'<rect x="{tx}" y="{y}" width="{tw}" height="{th}" rx="10" fill="#2A2333" stroke="#3B3150" stroke-width="2" shape-rendering="auto"/>')
        for letter, vals in ((a, "1;0"), (b, "0;1")):
            g, lw, lh = pixel_text(letter, 13, 4, 0, 0, "#C4B5FD")
            out.append(
                f'<g opacity="{vals[0]}" transform="translate({tx + (tw - lw) / 2:.0f} {y + (th - lh) / 2:.0f})">{g}'
                f'<animate attributeName="opacity" values="{vals}" keyTimes="0;0.5" calcMode="discrete" dur="{d}s" begin="-{i * 0.7:.1f}s" repeatCount="indefinite"/></g>'
            )
    return "".join(out)


def flow_chips(x, y):
    steps = ["채팅 담기", "ZBTI 분석", "My Avatar", "Mirror Chat", "My House"]
    n = len(steps)
    cyc = 7.5
    out = []
    for i, s in enumerate(steps):
        w = 24 + sum(15 if ord(ch) > 0x3000 else 8.6 for ch in s)
        w = round(w)
        a, b = round(i / n, 3), round((i + 1) / n, 3)
        if i == 0:
            vals, kt = "1;0", f"0;{b}"
        else:
            vals, kt = "0;1;0", f"0;{a};{b}"
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="16" fill="#8B5CF6" fill-opacity="0.13" stroke="#8B5CF6" stroke-opacity="0.45"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="16" fill="#8B5CF6" opacity="{vals[0]}">'
            f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" calcMode="discrete" dur="{cyc}s" repeatCount="indefinite"/></rect>'
            f'<text x="{x + w / 2}" y="{y + 21}" text-anchor="middle" font-size="14.5" font-weight="700" fill="#EDE9FE">{s}</text>'
        )
        x += w
        if i < n - 1:
            out.append(f'<text x="{x + 11}" y="{y + 21}" text-anchor="middle" font-size="14" fill="#6B6B78">›</text>')
            x += 22
    return "".join(out)


# ---------- scene ----------
MCX, MCY, MRX, MRY = 232, 176, 64, 92
frame, glass = pixel_ellipse(MCX, MCY, MRX, MRY, 12, 4, "#C084FC", "#8B5CF6")
FLOOR = 296

title_a, wa, _ = pixel_text("ZETA", 13, 5, 368, 64, "#FFFFFF")
title_b, wb, _ = pixel_text("MIRROR", 13, 5, 368 + wa + 22, 64, "url(#tg)")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="ZETA MIRROR: 수많은 캐릭터를 만나온 당신, 이제 당신이라는 캐릭터를 만날 시간" shape-rendering="crispEdges">
  <title>ZETA MIRROR</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#121214"/>
      <stop offset="1" stop-color="#1D1230"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.18" cy="0.5" r="0.32">
      <stop offset="0" stop-color="#8B5CF6" stop-opacity="0.35"/>
      <stop offset="1" stop-color="#8B5CF6" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="tg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#A78BFA"/>
      <stop offset="1" stop-color="#E9D5FF"/>
    </linearGradient>
    <linearGradient id="glassfill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2E2048"/>
      <stop offset="1" stop-color="#1A1328"/>
    </linearGradient>
    <pattern id="grid" width="8" height="8" patternUnits="userSpaceOnUse">
      <rect width="1" height="1" fill="#FFFFFF" fill-opacity="0.045"/>
    </pattern>
    <clipPath id="round"><rect width="{W}" height="{H}" rx="22"/></clipPath>
    <clipPath id="glass">{glass}</clipPath>
  </defs>
  <g clip-path="url(#round)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <rect width="{W}" height="{H}" fill="url(#glow)" shape-rendering="auto"/>
    {sparkles(26, (20, 20, 1260, 300))}
    <!-- floor -->
    <rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#16111F"/>
    <rect x="0" y="{FLOOR}" width="{W}" height="4" fill="#2C2140"/>
    {"".join(f'<rect x="{x}" y="{FLOOR + 16}" width="20" height="4" fill="#211933"/>' for x in range(8, W, 48))}
  </g>
  <!-- mirror -->
  <g>
    <g fill="url(#glassfill)">{glass}</g>
    <g clip-path="url(#glass)">
      {sparkles_free(6, (MCX - MRX, MCY - MRY, MCX + MRX, MCY + MRY))}
      <rect x="{MCX - MRX}" y="{MCY + 40}" width="{2 * MRX}" height="{MRY}" fill="#3B2A5C" opacity="0.6"/>
      {sprite(None, AVATAR, 5, MCX - 30, MCY + 84, mirror=True)}
      <g opacity="0.22">
        <polygon points="0,0 26,0 -94,{2 * MRY + 40} -120,{2 * MRY + 40}" fill="#FFFFFF" transform="translate({MCX - MRX - 140} {MCY - MRY - 20})" shape-rendering="auto">
          <animateTransform attributeName="transform" type="translate" values="{MCX - MRX - 40} {MCY - MRY - 20};{MCX + MRX + 160} {MCY - MRY - 20};{MCX + MRX + 160} {MCY - MRY - 20}" keyTimes="0;0.3;1" dur="6s" repeatCount="indefinite"/>
        </polygon>
      </g>
    </g>
    {frame}
    <rect x="{MCX - 20}" y="{MCY + MRY + 12}" width="40" height="{FLOOR - (MCY + MRY + 12)}" fill="#8B5CF6"/>
    <rect x="{MCX - 36}" y="{FLOOR - 8}" width="72" height="8" fill="#C084FC"/>
  </g>
  <!-- me -->
  {sprite(None, ME, 5, 58, FLOOR)}
  <g font-family="{TXT}">
    {bubble(36, 150, 118, "나랑 닮았네?", "#ECECF1", "#2A2333", (0.45, 0.70))}
    {bubble(196, 24, 136, "나야, 또 다른 너!", "#C084FC", "#1E1033", (0.70, 0.95))}
  </g>
  <!-- text -->
  <g>{title_a}{title_b}</g>
  <g font-family="{TXT}" shape-rendering="auto">
    <text x="370" y="160" font-size="23" font-weight="700" fill="#ECECF1">수많은 캐릭터를 만나온 당신, 이제 <tspan fill="#C4B5FD">당신이라는 캐릭터</tspan>를 만날 시간.</text>
    <text x="370" y="194" font-size="17" fill="#9A9AA6">제타 채팅으로 플레이 성향(ZBTI)을 찾고, 나를 닮은 아바타와 다시 대화하는 크롬 확장 프로그램</text>
    {flow_chips(370, 226)}
  </g>
  <g font-family="{TXT}" shape-rendering="auto">{zbti_tiles(990, 96)}</g>
  <g font-family="{TXT}" font-size="13" font-weight="600" shape-rendering="auto">
    <rect x="1036" y="26" width="214" height="30" rx="15" fill="#FFFFFF" fill-opacity="0.06" stroke="#C4B5FD" stroke-opacity="0.35"/>
    <text x="1143" y="46" text-anchor="middle" fill="#C4B5FD">Unofficial · 비공식 개인 프로젝트</text>
  </g>
</svg>
'''
open(OUT, "w").write(svg)
print(len(svg), "bytes; title", wa + 22 + wb)
