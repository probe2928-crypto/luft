"""LUFT 오리지널 케이스: 디자인 정의 → 상품 목업(img/case-*.jpg)과 제작용 인쇄 파일(print/*.png) 생성.
디자인 하나 = 뒷면 아트워크를 그리는 함수 (W×H 좌표, 1000×2060 기준 = 폰 뒷면 비율 약 1:2.06).
폰트: 이 작업 공간에 있는 Noto Sans CJK KR Black 을 가로로 압축(textLength)해 콘덴스드 워드마크로 쓴다.
"""
import json, sys, os, subprocess
W, H = 1000, 2060
DISPLAY = "font-family:'Noto Sans CJK KR';font-weight:900"
MONO = "font-family:'DejaVu Sans Mono'"

def word(x, y, text, size, width, fill="#141210", stroke=None, anchor="start", extra=""):
    st = f"fill:{fill};" if not stroke else f"fill:none;stroke:{stroke};stroke-width:{size*0.012:.1f}px;"
    return (f'<text x="{x}" y="{y}" style="{DISPLAY};font-size:{size}px;{st}letter-spacing:-0.01em" '
            f'textLength="{width}" lengthAdjust="spacingAndGlyphs" text-anchor="{anchor}" {extra}>{text}</text>')

def mono(x, y, text, size=34, fill="#141210", anchor="start", ls=0.12):
    return f'<text x="{x}" y="{y}" style="{MONO};font-size:{size}px;fill:{fill};letter-spacing:{ls}em" text-anchor="{anchor}">{text}</text>'

def art_mono(o):
    bg = o.get("bg", "#F1C7A6")
    return f'''<rect width="{W}" height="{H}" fill="{bg}"/>
<g transform="translate({W/2-10},{H*0.53}) rotate(-90)">{word(0, 0, "LUFT", 980, 1300, anchor="middle", extra='dominant-baseline="central"')}</g>
{mono(80, H-120, "TRAVEL LIGHT")}{mono(80, H-66, "EST. 2026")}'''

def art_boarding(o):
    bg = o.get("bg", "#E4D7C5"); name = o.get("name", "YOUR NAME HERE")
    bars = []
    x = 80; import random; r = random.Random(7)
    while x < W - 80:
        w = r.choice([4, 6, 10, 14]); bars.append(f'<rect x="{x}" y="{H-330}" width="{w}" height="190" fill="#141210"/>'); x += w + r.choice([6, 8, 12])
    return f'''<rect width="{W}" height="{H}" fill="{bg}"/>
{mono(80, 620, "BOARDING PASS · LUFT AIR", 36)}
{word(80, 900, "ICN", 300, 330)}{word(W/2, 870, "→", 150, 120, anchor="middle")}{word(W-80, 900, "ANY", 300, 340, anchor="end")}
{mono(80, 1040, "FLIGHT", 28, "#4A433D")}{mono(400, 1040, "GATE", 28, "#4A433D")}{mono(680, 1040, "SEAT", 28, "#4A433D")}
{mono(80, 1110, "LF26", 56, ls=0.02)}{mono(400, 1110, "07", 56, ls=0.02)}{mono(680, 1110, "14A", 56, ls=0.02)}
<line x1="80" y1="1210" x2="{W-80}" y2="1210" stroke="#141210" stroke-width="5" stroke-dasharray="20 14" opacity=".55"/>
{mono(80, 1300, "PASSENGER", 28, "#4A433D")}{mono(80, 1380, name, 54, ls=0.04)}
{"".join(bars)}'''

def art_ghost(o):
    bg = o.get("bg", "#D3DACB")
    rows = "".join(word(-40, 820 + i * 560, "LUFT", 700, 1080, stroke="#141210") for i in range(3))
    return f'''<rect width="{W}" height="{H}" fill="{bg}"/>{rows}<circle cx="{W-140}" cy="{H-170}" r="40" fill="#B4441F"/>'''

def art_tag(o):
    bg = o.get("bg", "#EEDFB2"); frm = o.get("from", ""); to = o.get("to", "")
    return f'''<rect width="{W}" height="{H}" fill="{bg}"/>
<line x1="{W/2}" y1="420" x2="{W/2+60}" y2="640" stroke="#141210" stroke-width="7"/>
<rect x="120" y="640" width="{W-240}" height="{H-860}" rx="60" fill="none" stroke="#141210" stroke-width="9"/>
<circle cx="{W/2}" cy="720" r="34" fill="none" stroke="#141210" stroke-width="9"/>
{word(190, 1080, "PACK", 320, 600)}{word(190, 1370, "LIGHT", 320, 620)}
{mono(190, 1640, "FROM", 34)}{mono(360, 1640, frm, 38, ls=0.04)}<line x1="190" y1="1665" x2="{W-190}" y2="1665" stroke="#141210" stroke-width="4"/>
{mono(190, 1760, "TO", 34)}{mono(360, 1760, to, 38, ls=0.04)}<line x1="190" y1="1785" x2="{W-190}" y2="1785" stroke="#141210" stroke-width="4"/>'''


def art_initial(o):
    # 모노그램: 손님 이니셜 2~3자를 크게 (이름·이니셜 각인 = 폰케이스 스테디셀러)
    bg = o.get("bg", "#EFCFCB"); ini = (o.get("initials") or "S.J").upper()[:5]
    letters = [c for c in ini if c.isalnum()][:3] or ["L", "F"]
    n = len(letters); size = 800 if n <= 2 else 600
    rows = "".join(word(W - 90, 1130 + i * (size * 0.86), ch, size, size * 0.62, anchor="end") for i, ch in enumerate(letters))
    return f'''<rect width="{W}" height="{H}" fill="{bg}"/>{rows}
{mono(80, 640, "MADE FOR", 30, "#4A433D")}{mono(80, 690, ".".join(letters) + ".", 40, ls=0.06)}
{mono(80, H-110, "LUFT ORIGINAL · NO. " + o.get("no", "001"), 28, "#4A433D")}'''

def art_route(o):
    # 보딩패스 v2: 출발·도착 공항코드, 이름, 날짜까지 손님이 정함 (여행 티켓 테마 = 여행 수요 인기)
    bg = o.get("bg", "#E4D7C5"); a = (o.get("from") or "ICN").upper()[:3]; b = (o.get("to") or "LIS").upper()[:3]
    name = (o.get("name") or "YOUR NAME").upper()[:18]; date = (o.get("date") or "2026.11.03").upper()[:10]
    import random; r = random.Random(a + b); bars = []; x = 80
    while x < W - 80:
        w = r.choice([4, 6, 10, 14]); bars.append(f'<rect x="{x}" y="{H-300}" width="{w}" height="170" fill="#141210"/>'); x += w + r.choice([6, 8, 12])
    return f'''<rect width="{W}" height="{H}" fill="{bg}"/>
<rect x="0" y="560" width="{W}" height="14" fill="#B4441F"/>
{mono(80, 650, "BOARDING PASS", 34)}{mono(W-80, 650, "LUFT AIR", 34, anchor="end")}
{word(80, 960, a, 330, 310)}{word(W-80, 960, b, 330, 310, anchor="end")}
<path d="M{W/2-70} 840 h120 l-30 -26 M{W/2+50} 840 l-30 26" stroke="#141210" stroke-width="10" fill="none" stroke-linecap="round"/>
{mono(80, 1090, "PASSENGER", 26, "#4A433D")}{mono(80, 1150, name, 52, ls=0.04)}
{mono(80, 1260, "DATE", 26, "#4A433D")}{mono(420, 1260, "SEAT", 26, "#4A433D")}{mono(680, 1260, "GATE", 26, "#4A433D")}
{mono(80, 1320, date, 46, ls=0.02)}{mono(420, 1320, "14A", 46, ls=0.02)}{mono(680, 1320, "07", 46, ls=0.02)}
<line x1="80" y1="1430" x2="{W-80}" y2="1430" stroke="#141210" stroke-width="5" stroke-dasharray="20 14" opacity=".55"/>
{mono(80, 1530, "GROUP", 26, "#4A433D")}{mono(80, 1590, "TRAVEL LIGHT", 40, ls=0.06)}
{"".join(bars)}'''

def art_stamp(o):
    # 투명 프로스트 케이스 위 여권 스탬프 (바탕 인쇄 없음 → 인쇄 파일은 투명 PNG)
    cities = [c.upper()[:10] for c in (o.get("cities") or ["SEOUL", "LISBON", "KYOTO"]) if c][:3]
    while len(cities) < 3: cities.append(["SEOUL", "LISBON", "KYOTO"][len(cities)])
    ink = ["#1F3A68", "#B4441F", "#2F6B4F", "#141210"]
    def circ(cx, cy, r, c, t, sub, rot):
        return f'''<g transform="rotate({rot} {cx} {cy})" opacity=".9"><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="9"/><circle cx="{cx}" cy="{cy}" r="{r-24}" fill="none" stroke="{c}" stroke-width="4"/>
<text x="{cx}" y="{cy+16}" style="{DISPLAY};font-size:{r*0.42:.0f}px;fill:{c}" text-anchor="middle" textLength="{r*1.25:.0f}" lengthAdjust="spacingAndGlyphs">{t}</text>
<text x="{cx}" y="{cy+r*0.52:.0f}" style="{MONO};font-size:{r*0.11:.0f}px;fill:{c};letter-spacing:.06em" text-anchor="middle">{sub}</text></g>'''
    def rect(x, y, w, h, c, t, sub, rot):
        return f'''<g transform="rotate({rot} {x+w/2} {y+h/2})" opacity=".9"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="none" stroke="{c}" stroke-width="9"/>
<text x="{x+w/2}" y="{y+h*0.56:.0f}" style="{DISPLAY};font-size:{h*0.42:.0f}px;fill:{c}" text-anchor="middle" textLength="{w*0.78:.0f}" lengthAdjust="spacingAndGlyphs">{t}</text>
<text x="{x+w/2}" y="{y+h*0.84:.0f}" style="{MONO};font-size:{h*0.12:.0f}px;fill:{c};letter-spacing:.12em" text-anchor="middle">{sub}</text></g>'''
    return (circ(720, 760, 190, ink[0], cities[0], "ARRIVED · 2026", -12) + rect(110, 1010, 520, 300, ink[1], cities[1], "DEPARTED · LUFT", 6)
            + circ(700, 1460, 170, ink[2], cities[2], "ENTRY · 07", 10) + rect(150, 1640, 440, 220, ink[3], "LUFT", "TRAVEL LIGHT", -5))

def art_strap(o):
    # 크로스 스트랩 맥세이프 케이스 (구조 제품 → 해외 OEM). 인쇄는 카드 포켓의 LUFT 1도만.
    pk = o.get("pocket", "#F2E8DA")
    return f'''<circle cx="{W/2}" cy="1000" r="230" fill="none" stroke="#141210" stroke-opacity=".12" stroke-width="26"/>
<rect x="110" y="1440" width="{W-220}" height="470" rx="60" fill="{pk}" stroke="#141210" stroke-opacity=".15" stroke-width="5"/>
{mono(170, 1530, "CARD × 2", 32, "#4A433D")}{word(170, 1840, "LUFT", 220, 330)}'''


# ───────── SEOUL COLLECTION (한국 유산 모티프: 일월오봉·달항아리·청자 운학·나전. 오래된 공공 유산의 '원리'만 빌려 직접 그린 단순화 도안) ─────────
import math as _m, random as _r

def seal(cx, cy, size, text, red="#B8322A"):
    """낙관(도장): 손님 이름 1~4자. 4자는 2×2(오른쪽 열 위→아래 먼저), 2~3자는 세로."""
    t = [c for c in (text or "서울") if c.strip()][:4] or ["서", "울"]
    s = size; x0, y0 = cx - s / 2, cy - s / 2
    g = [f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{s}" height="{s}" rx="{s*.08:.1f}" fill="{red}"/>',
         f'<rect x="{x0+s*.06:.1f}" y="{y0+s*.06:.1f}" width="{s*.88:.1f}" height="{s*.88:.1f}" rx="{s*.05:.1f}" fill="none" stroke="#F6EBDD" stroke-width="{s*.025:.1f}"/>']
    def ch(x, y, c, fs):
        return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" style="{DISPLAY};font-size:{fs:.0f}px;fill:#F6EBDD">{c}</text>'
    n = len(t)
    if n == 1: g.append(ch(cx, cy, t[0], s * .62))
    elif n == 4:
        q = s * .22
        for i, c in enumerate(t):
            col = 0 if i < 2 else 1; row = i % 2
            g.append(ch(cx + (q if col == 0 else -q), cy + (-q if row == 0 else q), c, s * .36))
    else:
        step = s * .78 / n
        for i, c in enumerate(t): g.append(ch(cx, y0 + s * .11 + step * (i + .5), c, step * .92))
    return "".join(g)

def m_peaks(x, y, w, h):
    """다섯 봉우리 + 소나무 + 물결 (일월오봉 구성 원리)"""
    base = y + h * .78
    cols = ["#2F5D4E", "#3E7562", "#2A5246", "#3E7562", "#2F5D4E"]
    tops = [(.1, .42), (.3, .22), (.5, .04), (.7, .22), (.9, .42)]
    g = []
    order = [0, 4, 1, 3, 2]
    for i in order:
        px, py = tops[i]; cx = x + w * px; ty = y + h * py; hw = w * (.17 if i != 2 else .2)
        g.append(f'<path d="M{cx-hw:.1f} {base:.1f} C{cx-hw*.5:.1f} {ty+h*.08:.1f} {cx-hw*.18:.1f} {ty:.1f} {cx:.1f} {ty:.1f} C{cx+hw*.18:.1f} {ty:.1f} {cx+hw*.5:.1f} {ty+h*.08:.1f} {cx+hw:.1f} {base:.1f} Z" fill="{cols[i]}"/>')
        for k in range(3):  # 능선 결
            yy = ty + (base - ty) * (.3 + k * .2)
            g.append(f'<path d="M{cx-hw*(.25+k*.15):.1f} {yy:.1f} Q{cx:.1f} {yy-h*.04:.1f} {cx+hw*(.25+k*.15):.1f} {yy:.1f}" stroke="#A9C9B5" stroke-opacity=".55" stroke-width="{w*.006:.1f}" fill="none"/>')
    for sx, flip in [(x + w * .06, 1), (x + w * .94, -1)]:  # 소나무
        g.append(f'<path d="M{sx:.1f} {y+h*.98:.1f} C{sx+flip*w*.03:.1f} {y+h*.8:.1f} {sx-flip*w*.02:.1f} {y+h*.62:.1f} {sx+flip*w*.04:.1f} {y+h*.5:.1f}" stroke="#8E3B22" stroke-width="{w*.022:.1f}" fill="none" stroke-linecap="round"/>')
        for k, (dx, dy) in enumerate([(.05, .5), (-.02, .6), (.07, .66)]):
            g.append(f'<ellipse cx="{sx+flip*w*dx:.1f}" cy="{y+h*dy:.1f}" rx="{w*.07:.1f}" ry="{h*.022:.1f}" fill="#1F4A3A"/>')
    wy = base; wave = []
    rows = 5; rh = (y + h - base) / rows
    for r in range(rows):
        yy = wy + r * rh; n = 7; seg = w / n; off = (r % 2) * seg / 2
        d = f"M{x-seg:.1f} {yy+rh:.1f} "
        for k in range(n + 2):
            sx = x - seg + off + k * seg
            d += f"Q{sx+seg/2:.1f} {yy-rh*.2:.1f} {sx+seg:.1f} {yy+rh:.1f} "
        d += f"L{x+w+seg:.1f} {y+h+5:.1f} L{x-seg:.1f} {y+h+5:.1f} Z"
        wave.append(f'<path d="{d}" fill="{["#1F3A5C","#24456B","#1F3A5C","#24456B","#1F3A5C"][r]}" stroke="#E9E1CF" stroke-width="{w*.006:.1f}"/>')
    return "".join(g) + "".join(wave)

def m_moonjar(cx, cy, w, ivory="#F3EEE3"):
    h = w * 1.02; t = cy - h / 2; b = cy + h / 2
    jar = (f"M{cx-w*.17:.1f} {t:.1f} L{cx+w*.17:.1f} {t:.1f} C{cx+w*.2:.1f} {t+h*.05:.1f} {cx+w*.5:.1f} {t+h*.12:.1f} {cx+w*.5:.1f} {t+h*.46:.1f} "
           f"C{cx+w*.5:.1f} {t+h*.8:.1f} {cx+w*.26:.1f} {b-h*.05:.1f} {cx+w*.18:.1f} {b:.1f} L{cx-w*.17:.1f} {b:.1f} "
           f"C{cx-w*.27:.1f} {b-h*.06:.1f} {cx-w*.49:.1f} {t+h*.8:.1f} {cx-w*.49:.1f} {t+h*.47:.1f} C{cx-w*.49:.1f} {t+h*.13:.1f} {cx-w*.21:.1f} {t+h*.05:.1f} {cx-w*.17:.1f} {t:.1f} Z")
    return (f'<defs><radialGradient id="mj" cx=".38" cy=".36" r=".7"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="{ivory}"/><stop offset="1" stop-color="#D9D0BF"/></radialGradient></defs>'
            f'<ellipse cx="{cx}" cy="{b+w*.02:.1f}" rx="{w*.36:.1f}" ry="{w*.05:.1f}" fill="#000" opacity=".16" filter="url(#mjs)"/>'
            f'<defs><filter id="mjs" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{w*.025:.1f}"/></filter></defs>'
            f'<path d="{jar}" fill="url(#mj)"/>'
            f'<path d="M{cx-w*.49:.1f} {t+h*.49:.1f} C{cx-w*.2:.1f} {t+h*.53:.1f} {cx+w*.2:.1f} {t+h*.45:.1f} {cx+w*.5:.1f} {t+h*.5:.1f}" stroke="#CFC5B2" stroke-width="{w*.006:.1f}" fill="none" opacity=".7"/>'
            f'<ellipse cx="{cx}" cy="{t:.1f}" rx="{w*.17:.1f}" ry="{w*.025:.1f}" fill="#E4DCCB"/>')

def crane(cx, cy, s, rot=0):
    """학(단순화): 흰 몸 + 검은 꽁지·목 + 붉은 정수리 (상감 느낌)"""
    return (f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot}) scale({s/100:.3f})">'
            f'<path d="M-40 0 C-20 -60 20 -70 30 -110 C10 -60 -5 -30 -40 0 Z" fill="#F7F5EE" stroke="#1E2A24" stroke-width="3"/>'
            f'<path d="M-30 4 C-10 50 30 60 50 95 C20 70 0 40 -30 4 Z" fill="#F7F5EE" stroke="#1E2A24" stroke-width="3"/>'
            f'<ellipse cx="-10" cy="0" rx="42" ry="14" fill="#F7F5EE" stroke="#1E2A24" stroke-width="3"/>'
            f'<path d="M28 -4 C48 -8 58 -22 72 -24" stroke="#1E2A24" stroke-width="6" fill="none" stroke-linecap="round"/>'
            f'<circle cx="74" cy="-25" r="7" fill="#F7F5EE" stroke="#1E2A24" stroke-width="2.5"/><circle cx="75" cy="-30" r="3.5" fill="#B8322A"/>'
            f'<path d="M80 -24 L100 -20" stroke="#1E2A24" stroke-width="3"/>'
            f'<path d="M-50 2 L-70 -4 M-50 4 L-72 8" stroke="#1E2A24" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M-20 10 L-75 30 M-14 12 L-72 38" stroke="#1E2A24" stroke-width="2.5"/></g>')

def cloud(cx, cy, s, col="#F7F5EE", line="#1E2A24"):
    return (f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s/100:.3f})" fill="{col}" stroke="{line}" stroke-width="3">'
            f'<path d="M-30 0 a16 16 0 0 1 14 -22 a18 18 0 0 1 32 2 a14 14 0 0 1 10 22 Z"/>'
            f'<path d="M-30 0 C-50 6 -60 -6 -78 4" fill="none"/></g>')

def m_celadon(x, y, w, h, cell=300, seed=3):
    g = []; rnd = _r.Random(seed)
    rows = int(h / cell) + 2; cols = int(w / cell) + 2
    for r in range(rows):
        for c in range(cols):
            cx = x + c * cell + (cell / 2 if r % 2 else 0); cy = y + r * cell * .9
            if (r + c) % 2 == 0:
                rr = cell * .36
                g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="none" stroke="#F7F5EE" stroke-width="{cell*.02:.1f}"/>'
                         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr*.88:.1f}" fill="none" stroke="#1E2A24" stroke-width="{cell*.008:.1f}"/>')
                g.insert(0, f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="#7E9F8C" opacity=".35"/>'); g.append(crane(cx - cell * .02, cy + cell * .04, cell * .3, rnd.choice([-18, -8, 6])))
            else:
                g.append(cloud(cx, cy, cell * .38))
                g.append(crane(cx + cell * .05, cy - cell * .18, cell * .22, rnd.choice([-30, 20])))
    return "".join(g)

def nacre_defs():
    return ('<defs><linearGradient id="nac" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F6D9EC"/><stop offset=".28" stop-color="#9FDCD8"/>'
            '<stop offset=".5" stop-color="#D3C8F7"/><stop offset=".72" stop-color="#F3E7B8"/><stop offset="1" stop-color="#93C9E6"/></linearGradient></defs>')

def nacre_flower(cx, cy, s):
    p = [f'<g transform="translate({cx:.1f} {cy:.1f})">']
    for k in range(8):
        p.append(f'<ellipse cx="0" cy="{-s*.42:.1f}" rx="{s*.16:.1f}" ry="{s*.34:.1f}" fill="url(#nac)" opacity=".92" transform="rotate({k*45})"/>')
    p.append(f'<circle r="{s*.14:.1f}" fill="#141414"/><circle r="{s*.08:.1f}" fill="url(#nac)"/></g>')
    return "".join(p)

def m_najeon(x, y, w, h, cell=260):
    g = [nacre_defs()]
    rows = int(h / cell) + 2; cols = int(w / cell) + 2
    for r in range(rows):
        for c in range(cols):
            cx = x + c * cell + (cell / 2 if r % 2 else 0); cy = y + r * cell * .86
            g.append(nacre_flower(cx, cy, cell * .5))
            g.append(f'<path d="M{cx+cell*.18:.1f} {cy:.1f} C{cx+cell*.3:.1f} {cy-cell*.25:.1f} {cx+cell*.45:.1f} {cy+cell*.2:.1f} {cx+cell*.5:.1f} {cy+cell*.05:.1f}" stroke="url(#nac)" stroke-width="{cell*.025:.1f}" fill="none" stroke-linecap="round" opacity=".85"/>')
            g.append(f'<rect x="{cx+cell*.5-cell*.03:.1f}" y="{cy+cell*.43-cell*.03:.1f}" width="{cell*.06:.1f}" height="{cell*.06:.1f}" fill="url(#nac)" transform="rotate(45 {cx+cell*.5:.1f} {cy+cell*.43:.1f})"/>')
    return "".join(g)

def art_ilwol(o):
    nm = o.get("seal", "서울")
    return (f'<rect width="{W}" height="{H}" fill="#EADFC6"/>'
            f'<circle cx="790" cy="640" r="96" fill="#C8442F"/><circle cx="210" cy="760" r="84" fill="#F8F4EA" stroke="#C9BBA0" stroke-width="5"/>'
            + m_peaks(0, 820, W, 1240) + seal(860, 180, 140, nm)
            + mono(560, 92, "SEOUL COLLECTION", 26, "#4A433D", ls=.2))

def art_moonjar(o):
    nm = o.get("seal", "서울")
    return (f'<rect width="{W}" height="{H}" fill="#D9DCDA"/>' + m_moonjar(500, 1180, 760)
            + f'<text x="905" y="130" style="{DISPLAY};font-size:84px;fill:#2B2A28;writing-mode:vertical-rl;letter-spacing:.12em">달항아리</text>'
            + mono(90, 1880, "JOSEON WHITE PORCELAIN", 28, "#4A4744", ls=.18) + mono(90, 1930, "SEOUL COLLECTION · NO.01", 24, "#6B6763", ls=.18)
            + seal(840, 1880, 130, nm))

def art_celadon(o):
    nm = o.get("seal", "서울")
    return (f'<defs><linearGradient id="cel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9C3B1"/><stop offset="1" stop-color="#8AAA98"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#cel)"/>' + m_celadon(-60, 120, W + 120, H, 330) + seal(850, 1880, 140, nm))

def art_najeon(o):
    nm = o.get("seal", "서울")
    return (f'<rect width="{W}" height="{H}" fill="#121212"/>' + m_najeon(-40, 80, W + 80, H, 340)
            + f'<rect x="0" y="{H-260}" width="{W}" height="260" fill="#121212" opacity=".85"/>'
            + mono(90, H - 130, "NAJEON · SEOUL COLLECTION", 28, "#E9E2D2", ls=.2) + seal(860, H - 140, 130, nm))

def scallop(cx, cy, r, n, depth=.18, rot=0):
    """꽃잎 가장자리처럼 물결진 원"""
    pts = []
    for k in range(n):
        a0 = _m.radians(rot + 360 * k / n); a1 = _m.radians(rot + 360 * (k + .5) / n); a2 = _m.radians(rot + 360 * (k + 1) / n)
        x0, y0 = cx + r * _m.cos(a0), cy + r * _m.sin(a0)
        qx, qy = cx + r * (1 + depth) * _m.cos(a1), cy + r * (1 + depth) * _m.sin(a1)
        x2, y2 = cx + r * _m.cos(a2), cy + r * _m.sin(a2)
        pts.append((f"M{x0:.1f} {y0:.1f} " if k == 0 else "") + f"Q{qx:.1f} {qy:.1f} {x2:.1f} {y2:.1f} ")
    return "".join(pts) + "Z"

def peony(cx, cy, s, c1="#E79AA0", c2="#C8505A", c3="#F6D6CF"):
    g = [f'<path d="{scallop(cx, cy, s, 9, .22)}" fill="{c1}"/>',
         f'<path d="{scallop(cx, cy - s*.05, s*.72, 8, .2, 12)}" fill="{c2}" opacity=".85"/>',
         f'<path d="{scallop(cx, cy - s*.08, s*.46, 7, .18, 30)}" fill="{c3}"/>',
         f'<circle cx="{cx}" cy="{cy - s*.08:.1f}" r="{s*.16:.1f}" fill="#E8B64A"/>']
    for k in range(9):  # 꽃잎 결
        a = _m.radians(40 * k)
        g.append(f'<path d="M{cx + s*.2*_m.cos(a):.1f} {cy + s*.2*_m.sin(a):.1f} L{cx + s*.9*_m.cos(a):.1f} {cy + s*.9*_m.sin(a):.1f}" stroke="{c2}" stroke-width="{s*.02:.1f}" opacity=".35"/>')
    return "".join(g)

def leaf(x, y, s, rot, col="#5C7F4E"):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot})"><path d="M0 0 C{s*.4:.1f} {-s*.35:.1f} {s*.9:.1f} {-s*.25:.1f} {s:.1f} 0 C{s*.9:.1f} {s*.25:.1f} {s*.4:.1f} {s*.35:.1f} 0 0 Z" fill="{col}"/>'
            f'<path d="M0 0 L{s*.92:.1f} 0" stroke="#3E5A33" stroke-width="{s*.03:.1f}"/></g>')

def art_peony(o):
    nm = o.get("seal", "서울")
    g = [f'<rect width="{W}" height="{H}" fill="#F1E7D3"/>']
    # 줄기
    g.append(f'<path d="M520 2060 C500 1700 560 1500 470 1250 C420 1100 520 900 600 760" stroke="#4E6B40" stroke-width="18" fill="none" stroke-linecap="round"/>')
    g.append(f'<path d="M500 1500 C620 1420 700 1300 760 1180" stroke="#4E6B40" stroke-width="14" fill="none" stroke-linecap="round"/>')
    g.append(f'<path d="M480 1300 C380 1250 300 1150 260 1060" stroke="#4E6B40" stroke-width="12" fill="none" stroke-linecap="round"/>')
    for x, y, s, r in [(560, 1620, 170, -150), (470, 1700, 150, -30), (600, 1380, 140, -160), (420, 1180, 130, -20), (700, 1000, 120, -140), (330, 1380, 120, -10)]:
        g.append(leaf(x, y, s, r))
    g.append(peony(610, 760, 200)); g.append(peony(770, 1170, 150, "#F0B9A8", "#D9705E")); g.append(peony(255, 1050, 130, "#E3A0B6", "#B54C6E"))
    # 괴석(바위) 단순화
    g.append(f'<path d="M80 2060 C60 1900 140 1820 120 1720 C110 1640 220 1600 260 1680 C300 1760 380 1740 400 1840 C420 1940 380 2000 420 2060 Z" fill="#8FA3A6"/>')
    g.append(f'<path d="M150 1760 C200 1740 230 1800 210 1850 M260 1900 C300 1880 330 1930 300 1970" stroke="#5E7477" stroke-width="10" fill="none" stroke-linecap="round"/>')
    g.append(mono(560, 92, "SEOUL COLLECTION", 26, "#4A433D", ls=.2))
    g.append(seal(860, 1900, 130, nm))
    return "".join(g)

def art_bojagi(o):
    nm = o.get("seal", "서울")
    pal = ["#3E5C86", "#C8553D", "#E6B84A", "#A9BE7B", "#E9A6A0", "#EDE6D6", "#7C5A8C", "#D8CBB3", "#5E8C7B"]
    rnd = _r.Random(11); rects = []
    def split(x, y, w, h, d):
        if d > 4 or (w < 260 and h < 260) or (d > 2 and rnd.random() < .25):
            rects.append((x, y, w, h)); return
        if w > h * rnd.uniform(.7, 1.3):
            k = w * rnd.uniform(.32, .68); split(x, y, k, h, d + 1); split(x + k, y, w - k, h, d + 1)
        else:
            k = h * rnd.uniform(.32, .68); split(x, y, w, k, d + 1); split(x, y + k, w, h - k, d + 1)
    split(0, 0, W, H, 0)
    g = [f'<rect width="{W}" height="{H}" fill="#EDE6D6"/>']
    last = None
    for i, (x, y, w, h) in enumerate(rects):
        c = rnd.choice([p for p in pal if p != last]); last = c
        g.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c}" opacity=".92"/>')
        g.append(f'<rect x="{x+6:.1f}" y="{y+6:.1f}" width="{max(w-12,1):.1f}" height="{max(h-12,1):.1f}" fill="none" stroke="#FBF7EE" stroke-width="3" stroke-dasharray="10 8" opacity=".75"/>')
    g.append(f'<g stroke="#2B2A28" stroke-width="5" opacity=".55" fill="none">' + "".join(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>' for x, y, w, h in rects) + '</g>')
    g.append(seal(850, 1910, 140, nm))
    return "".join(g)

def rosette(cx, cy, r):
    g = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2F4E8C"/>',
         f'<path d="{scallop(cx, cy, r*.86, 12, .16)}" fill="#F3EBDD"/>',
         f'<path d="{scallop(cx, cy, r*.68, 10, .18, 18)}" fill="#B5382D"/>',
         f'<path d="{scallop(cx, cy, r*.5, 8, .2)}" fill="#E3B23C"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r*.26:.1f}" fill="#3F7D6B"/><circle cx="{cx}" cy="{cy}" r="{r*.12:.1f}" fill="#F3EBDD"/>']
    return "".join(g)

def art_dancheong(o):
    nm = o.get("seal", "서울")
    g = [f'<rect width="{W}" height="{H}" fill="#3F7D6B"/>']
    y = 520
    while y < H + 200:
        stripes = [("#B5382D", 26), ("#F3EBDD", 10), ("#2F4E8C", 26), ("#F3EBDD", 10), ("#E3B23C", 18), ("#F3EBDD", 10), ("#2B2A28", 8)]
        yy = y
        for c, h in stripes:
            g.append(f'<rect x="0" y="{yy}" width="{W}" height="{h}" fill="{c}"/>'); yy += h
        for cx in (250, 750):
            g.append(rosette(cx, y + 230, 150))
        for cx in (0, 500, 1000):  # 반쪽 연화 사이 장식
            g.append(f'<path d="{scallop(cx, y + 230, 70, 8, .2)}" fill="#E3B23C"/><circle cx="{cx}" cy="{y+230}" r="30" fill="#B5382D"/>')
        y += 470
    g.append(f'<rect x="0" y="0" width="{W}" height="520" fill="#3F7D6B"/>')
    g.append(mono(560, 92, "SEOUL COLLECTION", 26, "#F3EBDD", ls=.2))
    g.append(seal(860, 200, 140, nm))
    return "".join(g)


# ───────── WEEK 261110 · STOCKHOLM (스웨덴: 스칸디나비아 미니멀 · 자연색 · 부드러운 기하. 원리만 빌린 LUFT 자체 도안) ─────────
def _ini(o, d="SJ"):
    t = [c for c in (o.get("initials") or d).upper() if c.isalnum()][:3]
    return t or list(d)

def art_lagom(o):
    # 파스텔 단색 + 이니셜 각인 (스테디셀러 요소) × 라곰: 해·언덕·호수를 원과 반원만으로, 색은 4가지만
    bg = o.get("bg", "#DCE1D2"); L = _ini(o)
    hills = (f'<circle cx="250" cy="1160" r="330" fill="#6F8A68"/><circle cx="760" cy="1200" r="300" fill="#A9BCA0"/>'
             f'<rect x="0" y="1160" width="{W}" height="140" fill="#8EA7B5"/><rect x="0" y="1160" width="{W}" height="10" fill="#F4EFE6" opacity=".7"/>'
             f'<rect x="0" y="1300" width="{W}" height="{H-1300}" fill="{bg}"/>')
    txt = ".".join(L)
    return (f'<rect width="{W}" height="{H}" fill="{bg}"/><circle cx="770" cy="560" r="150" fill="#E4B25E"/>{hills}'
            + word(W/2, 1700, txt, 420, min(820, 300 * len(L)), anchor="middle")
            + f'<line x1="90" y1="1780" x2="{W-90}" y2="1780" stroke="#141210" stroke-width="4"/>'
            + mono(90, 1840, "LAGOM", 30) + mono(W-90, 1840, "STOCKHOLM 59°N", 30, anchor="end")
            + mono(560, 820, "NOT TOO MUCH", 26, "#4A433D") + mono(560, 862, "NOT TOO LITTLE", 26, "#4A433D"))

def art_ferry(o):
    # 여행 티켓 테마 × 다도해 페리 승선권: 둥근 섬 실루엣, 호수색 띠, 큰 산세리프 목적지
    bg = o.get("bg", "#EBE2D2")
    to = (o.get("to") or "SANDHAMN").upper()[:9]; name = (o.get("name") or "YOUR NAME").upper()[:14]
    date = (o.get("date") or "2026.11.10")[:10]
    tw = min(840, 112 * len(to))
    isl = ('<g fill="#5E7A5A"><ellipse cx="230" cy="1235" rx="190" ry="70"/><ellipse cx="320" cy="1215" rx="110" ry="62"/>'
           '<ellipse cx="640" cy="1240" rx="130" ry="44"/><ellipse cx="860" cy="1245" rx="80" ry="30"/></g>'
           '<g fill="#3F5A45"><ellipse cx="300" cy="1195" rx="46" ry="54"/><ellipse cx="200" cy="1205" rx="34" ry="40"/><ellipse cx="660" cy="1212" rx="30" ry="34"/></g>')
    waves = "".join(f'<line x1="{80 + (i % 2) * 60}" y1="{1290 + i * 26}" x2="{W - 80 - (i % 3) * 70}" y2="{1290 + i * 26}" stroke="#F4EFE6" stroke-width="7" stroke-linecap="round" opacity=".8"/>' for i in range(4))
    return (f'<rect width="{W}" height="{H}" fill="{bg}"/><rect x="0" y="600" width="{W}" height="16" fill="#3E6B8A"/>'
            + mono(80, 690, "ARCHIPELAGO FERRY", 34) + mono(W-80, 690, "LUFT LINE", 34, anchor="end")
            + mono(80, 780, "FROM STHLM · TO", 28, "#4A433D") + word(80, 1010, to, 230, tw)
            + f'<rect x="0" y="1100" width="{W}" height="300" fill="#9DB7C6"/>' + isl + waves
            + mono(80, 1500, "PASSENGER", 26, "#4A433D") + mono(80, 1560, name, 50, ls=0.04)
            + mono(80, 1660, "DATE", 26, "#4A433D") + mono(500, 1660, "PIER", 26, "#4A433D") + mono(720, 1660, "DECK", 26, "#4A433D")
            + mono(80, 1720, date, 44, ls=0.02) + mono(500, 1720, "07", 44, ls=0.02) + mono(720, 1720, "SUN", 44, ls=0.02)
            + f'<line x1="80" y1="1800" x2="{W-80}" y2="1800" stroke="#141210" stroke-width="5" stroke-dasharray="20 14" opacity=".55"/>'
            + mono(80, 1870, "ADMIT ONE · TRAVEL LIGHT", 28))

def art_meadow(o):
    # 반투명 맥세이프 × 스웨덴 들꽃: 원·반원·줄기만으로 만든 꽃, 아래쪽에만 (가운데 맥세이프 자리는 비움)
    L = _ini(o, "SJ")
    import random; r = random.Random(46); g = []
    cols = ["#C2463B", "#D9A441", "#5872A8", "#E7A6A0", "#B98AC0"]
    for i in range(13):
        x = 70 + i * 72 + r.randint(-14, 14); top = r.randint(1360, 1640)
        g.append(f'<path d="M{x} {H-140} C {x + r.randint(-30, 30)} {top + 200}, {x} {top + 80}, {x} {top}" stroke="#4F6E4F" stroke-width="7" fill="none" stroke-linecap="round"/>')
        c = cols[i % len(cols)]; k = i % 3
        if k == 0:
            g.append(f'<circle cx="{x}" cy="{top}" r="34" fill="{c}"/><circle cx="{x}" cy="{top}" r="12" fill="#141210" opacity=".75"/>')
        elif k == 1:
            g.append(f'<path d="M{x-30} {top-40} L{x-15} {top-18} L{x} {top-46} L{x+15} {top-18} L{x+30} {top-40} Q{x+32} {top+12} {x} {top+12} Q{x-32} {top+12} {x-30} {top-40} Z" fill="{c}"/>')
        else:
            g.append("".join(f'<ellipse cx="{x}" cy="{top-22}" rx="11" ry="24" fill="{c}" transform="rotate({a} {x} {top})"/>' for a in range(0, 360, 60)) + f'<circle cx="{x}" cy="{top}" r="10" fill="#D9A441"/>')
        if i % 2: g.append(f'<ellipse cx="{x+22}" cy="{top+150}" rx="26" ry="10" fill="#6F8A68" transform="rotate(-30 {x+22} {top+150})"/>')
    txt = ".".join(L)
    return ("".join(g) + word(W-90, 760, txt, 200, min(360, 120 * len(L)), anchor="end")
            + mono(W-90, 820, "MEADOW · SVERIGE", 26, "#4A433D", anchor="end"))

CLEAR = {"stamp", "strap", "meadow"}

ARTS = {"mono": art_mono, "boarding": art_boarding, "ghost": art_ghost, "tag": art_tag, "initial": art_initial, "route": art_route, "stamp": art_stamp, "strap": art_strap,
        "ilwol": art_ilwol, "moonjar": art_moonjar, "celadon": art_celadon, "najeon": art_najeon,
        "peony": art_peony, "bojagi": art_bojagi, "dancheong": art_dancheong,
        "lagom": art_lagom, "ferry": art_ferry, "meadow": art_meadow}

# ===== LUFT 로고 (logo.py 와 같은 내용을 넣어 둠: 이 파일 하나로 동작) =====


def _wm_paths(h, s, variant="a"):
    """글자별 (path_d, width). 원점 0,0, 대문자 높이 h, 획 두께 s."""
    r = s / 2
    W = {"L": .56 * h, "U": .70 * h, "F": .56 * h, "T": .64 * h}
    out = []
    # L
    out.append((f"M{r:.2f} 0 V{h - r:.2f} H{W['L']:.2f}", W["L"]))
    # U : 아래가 둥근 U (스웨덴식 부드러움)
    w = W["U"]; rr = (w - s) / 2
    out.append((f"M{r:.2f} 0 V{h - r - rr:.2f} A{rr:.2f} {rr:.2f} 0 0 0 {w - r:.2f} {h - r - rr:.2f} V0", w))
    # F : 가운데 가로획을 살짝 짧게 (스위스 그로테스크 비례)
    w = W["F"]
    mid = .5 * h if variant != "b" else .48 * h
    out.append((f"M{r:.2f} {h:.2f} V{r:.2f} H{w:.2f} M{r:.2f} {mid:.2f} H{w * .82:.2f}", w))
    # T
    w = W["T"]
    out.append((f"M0 {r:.2f} H{w:.2f} M{w / 2:.2f} {r:.2f} V{h:.2f}", w))
    return out

def logo_wordmark_width(h, track=.13):
    return (.56 + .70 + .56 + .64) * h + 3 * track * h

def logo_wordmark(x, y, h, color="#141210", track=.13, weight=.2, variant="a"):
    s = weight * h
    g = [f'<g transform="translate({x:.2f} {y:.2f})" fill="none" stroke="{color}" stroke-width="{s:.2f}" stroke-linecap="butt" stroke-linejoin="miter">']
    cx = 0
    for d, w in _wm_paths(h, s, variant):
        g.append(f'<path transform="translate({cx:.2f} 0)" d="{d}"/>')
        cx += w + track * h
    g.append("</g>")
    return "".join(g)

def logo_symbol(cx, cy, d, color="#141210", bg="none", weight=.11):
    """수평선 위의 해: 수평선 위로 떠오르는 반원(외곽선) + 수평선. cy = 수평선 높이 기준 중심."""
    r = d / 2; s = weight * d
    hy = cy + r * .32           # 수평선
    rr = r - s / 2
    # 수평선 위쪽 원호만 (해가 반쯤 떠오름)
    import math
    dyh = hy - cy
    ax = math.sqrt(max(rr * rr - dyh * dyh, 0))
    return (f'<g fill="none" stroke="{color}" stroke-width="{s:.2f}">'
            f'<path d="M{cx - ax:.2f} {hy:.2f} A{rr:.2f} {rr:.2f} 0 1 1 {cx + ax:.2f} {hy:.2f}"/>'
            f'<path d="M{cx - r * 1.22:.2f} {hy:.2f} H{cx + r * 1.22:.2f}"/>'
            f'<path d="M{cx - r * .62:.2f} {hy + s * 2.1:.2f} H{cx + r * .62:.2f}" stroke-width="{s * .75:.2f}"/>'
            f'<path d="M{cx - r * .28:.2f} {hy + s * 3.9:.2f} H{cx + r * .28:.2f}" stroke-width="{s * .55:.2f}"/></g>')

def symbol_solid(cx, cy, d, color="#141210", knock="#F4EFE8"):
    """채운 원 버전 (도장·스티커·작은 크기용)."""
    r = d / 2
    hy = cy + r * .32
    return (f'<g><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{color}"/>'
            f'<rect x="{cx - r:.2f}" y="{hy - d * .035:.2f}" width="{d:.2f}" height="{d * .07:.2f}" fill="{knock}"/>'
            f'<rect x="{cx - r:.2f}" y="{hy + d * .1:.2f}" width="{d:.2f}" height="{d * .05:.2f}" fill="{knock}"/></g>')

def lockup(x, y, h, color="#141210", gap=.55):
    """심볼(높이 h) + 워드마크(높이 h). 반환: (svg, 전체 너비)."""
    sym = logo_symbol(x + h * .5, y + h * .5, h, color)
    wx = x + h + gap * h
    return sym + logo_wordmark(wx, y, h, color), h + gap * h + logo_wordmark_width(h)

def stacked(x, y, cell, color="#141210", bg=None, pad=.16):
    """LU/FT 2×2 스위스 블록. cell = 한 칸 크기."""
    h = cell * (1 - 2 * pad)
    s = .2 * h
    paths = _wm_paths(h, s)
    g = []
    if bg:
        g.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell * 2:.2f}" height="{cell * 2:.2f}" fill="{bg}"/>')
    for i, (d, w) in enumerate(paths):
        col, row = i % 2, i // 2
        ox = x + col * cell + (cell - w) / 2
        oy = y + row * cell + cell * pad
        g.append(f'<path transform="translate({ox:.2f} {oy:.2f})" d="{d}" fill="none" stroke="{color}" stroke-width="{s:.2f}"/>')
    return "".join(g)

def wordmark_soft(x, y, h, color="#141210", track=.13):
    """스웨덴 B안: 획 끝을 둥글게(round cap/join) — 더 부드럽고 친근함."""
    s = .2 * h
    g = [f'<g transform="translate({x:.2f} {y:.2f})" fill="none" stroke="{color}" stroke-width="{s:.2f}" stroke-linecap="round" stroke-linejoin="round">']
    cx = 0
    for d, w in _wm_paths(h, s):
        g.append(f'<path transform="translate({cx:.2f} 0)" d="{d}"/>')
        cx += w + track * h
    g.append("</g>")
    return "".join(g)

_lwm, _lww, _lsym = logo_wordmark, logo_wordmark_width, logo_symbol

# 새 LUFT 로고(수평선 위의 해 + 기하 워드마크)를 모든 케이스 뒷면 아래 가운데에 작게
BRAND_INK = {"ilwol": "#F3EEE3", "dancheong": "#F3EBDD", "najeon": "#E9E2D2", "bojagi": "#FBF7EE", "celadon": "#F7F5EE",
             "moonjar": "#2B2A28", "peony": "#2B2A28", "initial": "#141210", "route": "#141210", "tag": "#141210",
             "stamp": "#141210", "strap": None, "mono": None, "boarding": "#141210", "ghost": "#141210",
             "lagom": "#141210", "ferry": "#141210", "meadow": "#141210"}
def brand_mark(design):
    c = BRAND_INK.get(design, "#141210")
    if not c: return ""
    h = 30; sym = h * 1.05; gap = h * .5
    w = sym + gap + _lww(h)
    x = (W - w) / 2; y = H - 96
    bg = ""
    if design in ("bojagi", "dancheong", "celadon", "ilwol"):
        bg = f'<rect x="{x - 26:.0f}" y="{y - 22:.0f}" width="{w + 52:.0f}" height="{h + 44:.0f}" rx="{(h + 44) / 2:.0f}" fill="#2B2A28" opacity=".88"/>'
    return bg + _lsym(x + sym / 2, y + h * .42, sym, c) + _lwm(x + sym + gap, y, h, c)

def svg_print(design, opts):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{ARTS[design](opts)}{brand_mark(design)}</svg>'

def svg_mock(design, opts):
    # 케이스 목업: 둥근 모서리 + 카메라 섬 + 은은한 그림자, 흰 배경 (쇼핑몰에서 multiply 로 배경색에 녹음)
    pad = 220; cw, ch = W, H; R = 150
    cam = f'''<rect x="{pad+60}" y="{pad+60}" width="400" height="400" rx="110" fill="#141210" fill-opacity=".10"/>
<circle cx="{pad+165}" cy="{pad+165}" r="70" fill="#2A2622"/><circle cx="{pad+165}" cy="{pad+355}" r="70" fill="#2A2622"/><circle cx="{pad+355}" cy="{pad+260}" r="70" fill="#2A2622"/>
<circle cx="{pad+165}" cy="{pad+165}" r="34" fill="#46403A"/><circle cx="{pad+165}" cy="{pad+355}" r="34" fill="#46403A"/><circle cx="{pad+355}" cy="{pad+260}" r="34" fill="#46403A"/>'''
    TW, TH = cw + 2 * pad, ch + 2 * pad
    body = ""
    if design in CLEAR:  # 투명 프로스트: 폰 뒷면(그래파이트)이 비치는 반투명 층
        body = f'<rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="#3A3A3E"/><rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="#F7F7F8" fill-opacity=".86"/>'
    hw = ""
    if design == "strap":  # 상단 스트랩 고리(크롬 골드) + 스트랩 일부
        hw = f'''<path d="M{pad+70} {pad+120} C {pad-160} {pad-60}, {pad-140} {pad+900}, {pad-60} {TH}" stroke="#B4441F" stroke-width="34" fill="none" stroke-linecap="round"/>
<path d="M{pad+cw-70} {pad+120} C {pad+cw+160} {pad-60}, {pad+cw+140} {pad+900}, {pad+cw+60} {TH}" stroke="#B4441F" stroke-width="34" fill="none" stroke-linecap="round"/>
<rect x="{pad+40}" y="{pad+92}" width="60" height="60" rx="16" fill="#C9A86A"/><rect x="{pad+cw-100}" y="{pad+92}" width="60" height="60" rx="16" fill="#C9A86A"/>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}">
<defs><clipPath id="c"><rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" rx="{R}"/></clipPath>
<filter id="s" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="40"/></filter>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".06"/></linearGradient></defs>
<rect width="{TW}" height="{TH}" fill="#fff"/>
<rect x="{pad+40}" y="{pad+90}" width="{cw-80}" height="{ch-60}" rx="{R}" fill="#3C2A1A" opacity=".28" filter="url(#s)"/>
<g clip-path="url(#c)">{body}<g transform="translate({pad},{pad})">{ARTS[design](opts)}{brand_mark(design)}</g>{cam}<rect x="{pad}" y="{pad}" width="{cw}" height="{ch}" fill="url(#g)"/></g>
<rect x="{pad+3}" y="{pad+3}" width="{cw-6}" height="{ch-6}" rx="{R-3}" fill="none" stroke="#141210" stroke-opacity=".14" stroke-width="6"/>
{hw}</svg>'''

# ───────── WEEK 261123 · SEOUL · 기와 (처마 곡선 + 수키와 골 + 수막새 연꽃 원판 + 그 위의 해. 옛 기와지붕의 구성 원리만 빌려 직접 그린 도안) ─────────
def _eave(x):   # 처마선: 가운데가 낮고 양끝이 들린 곡선
    t = (x - 500) / 500; return 1590 - 95 * t * t
def _ridge(x):  # 용마루
    t = (x - 500) / 500; return 1015 - 45 * t * t

def sumaksae(cx, cy, r):
    """수막새: 둥근 막새 + 8엽 연꽃 + 자방 + 연주(구슬 테)"""
    g = [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#6E727A"/>',
         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*.84:.1f}" fill="#858A92"/>']
    for k in range(12):  # 연주문
        a = _m.radians(30 * k)
        g.append(f'<circle cx="{cx + r*.92*_m.cos(a):.1f}" cy="{cy + r*.92*_m.sin(a):.1f}" r="{r*.05:.1f}" fill="#B9BCC1"/>')
    for k in range(8):  # 연꽃잎
        a = 45 * k - 90
        g.append(f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({a})"><path d="M{r*.2:.1f} 0 C{r*.35:.1f} {-r*.2:.1f} {r*.7:.1f} {-r*.18:.1f} {r*.74:.1f} 0 C{r*.7:.1f} {r*.18:.1f} {r*.35:.1f} {r*.2:.1f} {r*.2:.1f} 0 Z" fill="#C9CCD0"/></g>')
    g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*.2:.1f}" fill="#6E727A"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*.07:.1f}" fill="#C9CCD0"/>')
    return "".join(g)

def art_giwa(o):
    nm = o.get("seal", "서울")
    g = ['<defs><linearGradient id="gwsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9DCCB"/><stop offset="1" stop-color="#F1C7A6"/></linearGradient>'
         '<linearGradient id="gwrib" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4A4E55"/><stop offset=".45" stop-color="#7A7F87"/><stop offset="1" stop-color="#3C4046"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="#E4D7C5"/>',
         f'<rect width="{W}" height="1200" fill="url(#gwsky)"/>',
         # 해: 지붕(수평선) 위에 — LUFT 심볼과 같은 구성
         f'<circle cx="640" cy="800" r="118" fill="#C8442F"/>']
    xs = [i * 10 for i in range(0, 101)]
    ridge = " ".join(f"{x} {_ridge(x):.1f}" for x in xs); eave = " ".join(f"{x} {_eave(x):.1f}" for x in reversed(xs))
    g.append(f'<path d="M{ridge.replace(" ", " ", 1)} L{eave} Z" fill="#2E3136"/>'.replace("M0 ", "M0 ", 1))
    # 수키와 골 (세로 볼록 기와줄)
    pitch = 66
    for i in range(-1, 17):
        cx = 17 + i * pitch
        x0, x1 = cx - 22, cx + 22
        top0, top1 = _ridge(x0) + 34, _ridge(x1) + 34
        bot0, bot1 = _eave(x0) - 6, _eave(x1) - 6
        g.append(f'<path d="M{x0} {top0:.1f} L{x1} {top1:.1f} L{x1} {bot1:.1f} L{x0} {bot0:.1f} Z" fill="url(#gwrib)"/>')
        # 기와 한 장씩 겹친 마디
        ytop, ybot = _ridge(cx) + 34, _eave(cx) - 20
        y = ytop + 58
        while y < ybot:
            g.append(f'<path d="M{x0} {y + (_eave(x0)-_eave(cx))*((y-ytop)/(ybot-ytop)):.1f} Q{cx} {y + 12:.1f} {x1} {y + (_eave(x1)-_eave(cx))*((y-ytop)/(ybot-ytop)):.1f}" stroke="#2A2D31" stroke-width="5" fill="none" opacity=".75"/>')
            y += 62
    # 용마루: 어두운 띠 + 흰 회줄
    rtop = " ".join(f"{x} {_ridge(x)-30:.1f}" for x in xs); rbot = " ".join(f"{x} {_ridge(x)+34:.1f}" for x in reversed(xs))
    g.append(f'<path d="M{rtop} L{rbot} Z" fill="#26282C"/>')
    g.append('<path d="M' + " L".join(f"{x} {_ridge(x)+12:.1f}" for x in xs) + '" stroke="#EDE7DC" stroke-width="10" fill="none"/>')
    # 처마 밑 그림자 + 서까래 끝
    sh_top = " ".join(f"{x} {_eave(x)+10:.1f}" for x in xs); sh_bot = " ".join(f"{x} {_eave(x)+96:.1f}" for x in reversed(xs))
    g.append(f'<path d="M{sh_top} L{sh_bot} Z" fill="#1E1F22"/>')
    for i in range(0, 26):
        cx = 20 + i * 40
        g.append(f'<circle cx="{cx}" cy="{_eave(cx)+62:.1f}" r="13" fill="#3F7D6B"/><circle cx="{cx}" cy="{_eave(cx)+62:.1f}" r="6" fill="#E3B23C"/>')
    # 수막새 줄(처마 끝)
    for i in range(-1, 17):
        cx = 17 + i * pitch
        g.append(sumaksae(cx, _eave(cx) + 2, 29))
    # 글자
    g.append(f'<text x="905" y="130" style="{DISPLAY};font-size:84px;fill:#2B2A28;writing-mode:vertical-rl;letter-spacing:.12em">기와</text>')
    g.append(mono(90, 1880, "GIWA · EAVES OF SEOUL", 28, "#4A4744", ls=.18))
    g.append(mono(90, 1930, "SEOUL COLLECTION · NO.08", 24, "#6B6763", ls=.18))
    g.append(seal(840, 1880, 130, nm))
    return "".join(g)

ARTS["giwa"] = art_giwa
BRAND_INK["giwa"] = "#2B2A28"

if __name__ == "__main__":
    # 사용: python gen.py out_dir '[{"design":"mono","id":"case-mono","opts":{}}]'
    out = sys.argv[1]; items = json.loads(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    for it in items:
        open(f"{out}/{it['id']}.mock.svg", "w").write(svg_mock(it["design"], it.get("opts", {})))
        open(f"{out}/{it['id']}.print.svg", "w").write(svg_print(it["design"], it.get("opts", {})))
    print("ok", len(items))
