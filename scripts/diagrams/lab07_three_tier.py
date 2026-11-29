"""Builds 07-three-tier-vnet/diagrams/three-tier-flow.svg: an animated view of lab 07.
One VNet, three subnets, an NSG on each subnet. Eight test requests run in
order: internet to web, home to a private IP, web to app, web to db, app to
db, app-01 to app-02 in the same subnet, a control test, and finally web to
db again after the deny rule is deleted. The NSG rule that decides each
request lights up in its subnet's rule list.

Each phase has a short caption at the TOP that changes exactly when the
movement it describes happens. Dark Biira colourway, CSS animation only.

Usage: python lab07_three_tier.py <output.svg>
"""
import sys

OUT = sys.argv[1]

BG, PANEL, EDGE, GRID = "#060D1F", "#0A1830", "#1C3050", "#101F38"
NAVY = "#08152F"
CYAN, CYAN_SOFT, ICE = "#2DD4E8", "#9BE8F2", "#D6EEF4"
SLATE_L, SLATE_D = "#8FA3BF", "#3A4B66"
GREEN, GREEN_D = "#2BD99F", "#0F3B31"
RED, RED_D = "#FF6B5E", "#3A1620"
AMBER, AMBER_D = "#FFC04D", "#3A2C10"
VIOLET, VIOLET_D = "#A78BFA", "#1E1640"
WHITE = "#F4FAFD"
# Tier colours are identity only; green, red and amber are kept for outcomes.
T_WEB, T_APP, T_DB = "#2DD4E8", "#60A5FA", "#F0ABFC"
FONT = "Segoe UI, -apple-system, Helvetica, Arial, sans-serif"
MONO = "Cascadia Mono, Consolas, Menlo, monospace"

W, H = 1200, 860
CYCLE = 36
PH = [(round(i * 0.123, 3), round((i + 1) * 0.123, 3)) for i in range(8)]
PH[-1] = (PH[-1][0], 0.985)
P1, P2, P3, P4, P5, P6, P7, P8 = PH

css = [f"""
.t{{font-family:{FONT};fill:{ICE}}}
.m{{font-family:{MONO}}}
@media (prefers-reduced-motion: reduce){{ .anim{{animation:none!important;opacity:1!important;transform:none!important}} }}
@keyframes sweep{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}
"""]
_n = [0]


def pct(f):
    return f"{f * 100:.1f}%"


def win(*spans, fade=0.008):
    """A class visible only inside the given (on, off) fractions of the cycle."""
    _n[0] += 1
    name = f"w{_n[0]}"
    frames = []
    for on, off in spans:
        frames += [(0.0, 1)] if on <= 0 else [(on - 0.001, 0), (on + fade, 1)]
        frames += [(1.0, 1)] if off >= 0.985 else [(off, 1), (off + fade, 0)]
    if frames[0][0] > 0:
        frames.insert(0, (0.0, 0))
    if frames[-1][0] < 1:
        frames.append((1.0, 0))
    kf = "".join(f"{pct(t)}{{opacity:{o}}}" for t, o in frames)
    css.append(f"@keyframes {name}{{{kf}}}.{name}{{animation:{name} {CYCLE}s linear infinite}}")
    return f"anim {name}"


def mover(span, dx, dy, travel=0.5):
    """Slides by (dx, dy) during the first part of span, holds, visible only in span."""
    _n[0] += 1
    name = f"mv{_n[0]}"
    a, b = span
    mid = a + (b - a) * travel
    t0, t1 = "translate(0px,0px)", f"translate({dx}px,{dy}px)"
    kf = (f"0%{{opacity:0;transform:{t0}}}"
          f"{pct(max(a - 0.001, 0))}{{opacity:0;transform:{t0}}}"
          f"{pct(a + 0.008)}{{opacity:1;transform:{t0}}}"
          f"{pct(mid)}{{opacity:1;transform:{t1}}}"
          f"{pct(b - 0.004)}{{opacity:1;transform:{t1}}}"
          f"{pct(b + 0.004)}{{opacity:0;transform:{t1}}}"
          f"100%{{opacity:0;transform:{t1}}}")
    css.append(f"@keyframes {name}{{{kf}}}.{name}{{animation:{name} {CYCLE}s cubic-bezier(.45,.05,.35,1) infinite}}")
    return f"anim {name}"


def at(span, frac):
    a, b = span
    return a + (b - a) * frac


def after(span):
    """The result half of a phase: from the moment the request arrives."""
    return (at(span, 0.5), span[1])


body = []
add = body.append

add(f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>')
add(f'<rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>')

# masthead
add(f'<g transform="translate(52 50)">'
    f'<path d="M0 -26 L20 -17 V4 Q20 16 0 26 Q-20 16 -20 4 V-17 Z" fill="{NAVY}" stroke="{CYAN}" stroke-width="2.5" filter="url(#glowC)"/>'
    f'<circle r="12" fill="none" stroke="{CYAN}" stroke-width="1" opacity="0.5"/><circle r="4" fill="{CYAN}"/>'
    f'<g class="anim" style="animation:sweep 6s linear infinite;transform-origin:0px 0px">'
    f'<path d="M0 0 L-7 -16 A17 17 0 0 1 7 -16 Z" fill="{CYAN}" opacity="0.45"/></g></g>')
add(f'<text class="t" x="96" y="42" font-size="24" font-weight="700" style="fill:{WHITE}">Three tiers, three guards: which requests get through, and why</text>')
add(f'<text class="t" x="96" y="70" font-size="14" style="fill:{CYAN_SOFT}">az-104-labs &#183; lab 07 three-tier VNet &#183; subnet NSGs, rule priority, AllowVnetInBound</text>')
add(f'<rect x="0" y="92" width="{W}" height="2" fill="{CYAN}" opacity="0.9"/>')

# TOP caption strip: one short line per phase, switching with the movement
TOPS = [
    (P1, GREEN, "1  Internet to web-01 on port 80: allowed"),
    (P2, RED, "2  Home straight to app-01 (10.70.2.4): a private address, no route in"),
    (P3, GREEN, "3  web-01 to app-01 on 8080: allowed"),
    (P4, RED, "4  web-01 straight to the database on 5432: blocked"),
    (P5, GREEN, "5  app-01 (reached by SSH jump through web-01) to the database on 5432: allowed"),
    (P6, RED, "6  app-01 to app-02, same subnet, same NSG: blocked"),
    (P7, GREEN, "7  Control: web-01 to app-02 on 8080 works, so app-02 is healthy"),
    (P8, AMBER, "8  Delete nsg-db's deny rule: web reaches the database again"),
]
add(f'<rect x="24" y="106" width="{W - 48}" height="42" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, text in TOPS:
    add(f'<g class="{win(span)}"><rect x="24" y="106" width="6" height="42" rx="3" fill="{hue}"/>'
        f'<text class="t" x="{W / 2}" y="133" font-size="16" font-weight="700" text-anchor="middle" style="fill:{hue}">{text}</text></g>')

# home / internet
HX, HY, HW, HH = 24, 330, 190, 100
add(f'<rect x="{HX}" y="{HY}" width="{HW}" height="{HH}" rx="14" fill="{PANEL}" stroke="{SLATE_L}" stroke-width="1.4"/>')
add(f'<text class="t" x="{HX + 16}" y="{HY + 30}" font-size="15.5" font-weight="800" style="fill:{WHITE}">You (internet)</text>')
add(f'<text class="t" x="{HX + 16}" y="{HY + 52}" font-size="11.5" style="fill:{SLATE_L}">home network</text>')
add(f'<text class="t" x="{HX + 16}" y="{HY + 72}" font-size="11.5" style="fill:{SLATE_L}">curl.exe, then SSH</text>')

# VNet
VX, VY, VW, VH = 236, 162, 940, 540
add(f'<rect x="{VX}" y="{VY}" width="{VW}" height="{VH}" rx="16" fill="none" stroke="#5B7BA6" stroke-width="1.6" stroke-dasharray="6 6"/>')
add(f'<text class="t" x="{VX + 18}" y="{VY + 24}" font-size="14" font-weight="800" style="fill:{WHITE}">vnet-lab-3tier &#183; 10.70.0.0/16</text>')
add(f'<text class="t" x="{VX + 270}" y="{VY + 24}" font-size="11.5" style="fill:{SLATE_L}">private subnets: no internet out without a public IP</text>')

# subnets, each with its NSG rule list (top) and VMs (below)
COLS = {
    "web": (256, T_WEB, "snet-web &#183; 10.70.1.0/24", "nsg-web"),
    "app": (562, T_APP, "snet-app &#183; 10.70.2.0/24", "nsg-app"),
    "db": (868, T_DB, "snet-db &#183; 10.70.3.0/24", "nsg-db"),
}
CW, CY, CH = 290, 196, 490
RULES = {
    "web": [("100", "allow 22 from my IP", GREEN), ("110", "allow 80 from Internet", GREEN), ("65000", "AllowVnetInBound (default)", SLATE_L)],
    "app": [("100", "allow 8080 from snet-web", GREEN), ("110", "allow 22 from snet-web", GREEN), ("4000", "deny VirtualNetwork", RED)],
    "db": [("100", "allow 5432 from snet-app", GREEN), ("110", "allow 22 from snet-web", GREEN), ("4000", "deny VirtualNetwork", RED), ("65000", "AllowVnetInBound (default)", SLATE_L)],
}
RULE_Y0, RULE_DY = CY + 64, 22


def rule_y(col, idx):
    return RULE_Y0 + idx * RULE_DY


for key, (x, hue, title, nsg) in COLS.items():
    add(f'<rect x="{x}" y="{CY}" width="{CW}" height="{CH}" rx="14" fill="{PANEL}" stroke="{hue}" stroke-width="1.5"/>')
    add(f'<text class="t" x="{x + 16}" y="{CY + 24}" font-size="14" font-weight="800" style="fill:{hue}">{title}</text>')
    add(f'<rect x="{x + 12}" y="{CY + 34}" width="{CW - 24}" height="{len(RULES[key]) * RULE_DY + 30}" rx="9" fill="{VIOLET_D}" stroke="{VIOLET}" stroke-width="1"/>')
    add(f'<text class="t" x="{x + 22}" y="{CY + 50}" font-size="11.5" font-weight="800" style="fill:{VIOLET}">{nsg} (on the subnet)</text>')
    for i, (prio, text, rh) in enumerate(RULES[key]):
        y = rule_y(key, i)
        # the 4000 rule on nsg-db disappears in phase 8; its default 65000 is hidden until then
        if key == "db" and prio == "4000":
            cls = f' class="{win((0, P8[0] + 0.01))}"'
        elif key == "db" and prio == "65000":
            cls = f' class="{win((P8[0] + 0.01, 0.985))}"'
        else:
            cls = ""
        add(f'<g{cls}><text class="t m" x="{x + 24}" y="{y + 12}" font-size="11" font-weight="700" style="fill:{rh}">{prio}</text>'
            f'<text class="t" x="{x + 74}" y="{y + 12}" font-size="11.5" style="fill:{ICE}">{text}</text></g>')
# phase 8: the deleted rule shown struck out in place of the live one
y4000 = rule_y("db", 2)
add(f'<g class="{win((P8[0] + 0.01, 0.985))}"><text class="t m" x="{COLS["db"][0] + 24}" y="{y4000 + 12}" font-size="11" style="fill:{SLATE_D}">4000</text>'
    f'<text class="t" x="{COLS["db"][0] + 74}" y="{y4000 + 12}" font-size="11.5" style="fill:{SLATE_D}">deny VirtualNetwork (deleted)</text>'
    f'<line x1="{COLS["db"][0] + 22}" y1="{y4000 + 8}" x2="{COLS["db"][0] + 260}" y2="{y4000 + 8}" stroke="{RED}" stroke-width="1.5"/></g>')


def hit(span, col, idx, hue):
    """Highlights the rule that decided a request, from the moment it arrives."""
    x = COLS[col][0]
    y = rule_y(col, idx)
    add(f'<g class="{win(after(span))}"><rect x="{x + 16}" y="{y - 4}" width="{CW - 32}" height="22" rx="6" fill="none" stroke="{hue}" stroke-width="2" filter="url(#glowW)"/></g>')


# VMs
VMW, VMH = 230, 76
VMS = {
    "web01": (COLS["web"][0] + 30, 380, "vm-web-01", "10.70.1.4 &#183; :80 &#183; public IP", T_WEB),
    "app01": (COLS["app"][0] + 30, 380, "vm-app-01", "10.70.2.4 &#183; :8080", T_APP),
    "app02": (COLS["app"][0] + 30, 560, "vm-app-02", "10.70.2.5 &#183; :8080", T_APP),
    "db01": (COLS["db"][0] + 30, 380, "vm-db-01", "10.70.3.4 &#183; :5432", T_DB),
}
for key, (x, y, name, sub, hue) in VMS.items():
    add(f'<rect x="{x}" y="{y}" width="{VMW}" height="{VMH}" rx="12" fill="{NAVY}" stroke="{hue}" stroke-width="1.3"/>')
    add(f'<text class="t" x="{x + 16}" y="{y + 30}" font-size="14.5" font-weight="800" style="fill:{WHITE}">{name}</text>')
    add(f'<text class="t m" x="{x + 16}" y="{y + 54}" font-size="11" style="fill:{SLATE_L}">{sub}</text>')
    # the guard sits on every NIC in the subnet, not on the subnet's edge
    add(f'<g transform="translate({x + VMW - 22} {y + 22})"><path d="M0 -12 L10 -8 V2 Q10 9 0 13 Q-10 9 -10 2 V-8 Z" fill="{VIOLET_D}" stroke="{VIOLET}" stroke-width="1.4"/></g>')


def centre(key):
    x, y, *_ = VMS[key]
    return x + VMW / 2, y + VMH / 2


PILL_W, PILL_H = 120, 28


def request(span, start, end, label):
    """A pill that travels from start (x, y) to end (x, y), both pill centres."""
    sx, sy = start
    ex, ey = end
    cls = mover(span, ex - sx, ey - sy)
    add(f'<g class="{cls}"><rect x="{sx - PILL_W / 2}" y="{sy - PILL_H / 2}" width="{PILL_W}" height="{PILL_H}" rx="14" fill="{WHITE}" filter="url(#glowC)"/>'
        f'<text class="t" x="{sx}" y="{sy + 5}" font-size="12" font-weight="800" text-anchor="middle" style="fill:{NAVY}">{label}</text></g>')


def result(span, x, y, ok, text, warn=False, w=260):
    hue, dark = (AMBER, AMBER_D) if warn else ((GREEN, GREEN_D) if ok else (RED, RED_D))
    add(f'<g class="{win(after(span))}"><rect x="{x}" y="{y}" width="{w}" height="28" rx="9" fill="{dark}" stroke="{hue}" stroke-width="1.3"/>'
        f'<text class="t m" x="{x + w / 2}" y="{y + 19}" font-size="11.5" font-weight="700" text-anchor="middle" style="fill:{hue}">{text}</text></g>')


def path(span, d, hue):
    add(f'<g class="{win(span)}"><path d="{d}" fill="none" stroke="{hue}" stroke-width="2" stroke-dasharray="4 6" opacity="0.8"/></g>')


wx, wy = centre("web01")
a1x, a1y = centre("app01")
a2x, a2y = centre("app02")
dx_, dy_ = centre("db01")
home = (HX + HW / 2, HY + HH / 2)
LOW = 500  # lane under the top row, used for web to db

# 1 internet to web :80
path(P1, f"M{HX + HW} {wy} L{wx - VMW / 2} {wy}", GREEN)
request(P1, (HX + HW - PILL_W / 2 + 20, wy + 34), (wx - VMW / 2 - PILL_W / 2 + 6, wy + 34), "HTTP :80")
hit(P1, "web", 1, GREEN)
result(P1, VMS["web01"][0] - 15, 470, True, "hello from vm-web-01")

# 2 home to a private IP: stops at the VNet edge
L2 = HY + HH + 50
path(P2, f"M{home[0]} {HY + HH} L{home[0]} {L2} L{VX} {L2}", RED)
request(P2, (home[0], L2), (VX - PILL_W / 2 - 8, L2), "10.70.2.4")
add(f'<g class="{win(after(P2))}"><rect x="{VX - 6}" y="{L2 - 30}" width="12" height="60" rx="4" fill="{RED_D}" stroke="{RED}"/></g>')
result(P2, 24, L2 + 30, False, "timed out: not routable", w=196)

# 3 web to app-01 :8080
path(P3, f"M{wx + VMW / 2} {wy} L{a1x - VMW / 2} {a1y}", GREEN)
request(P3, (wx + VMW / 2, wy), (a1x - VMW / 2 - PILL_W / 2 + 6, a1y), ":8080")
hit(P3, "app", 0, GREEN)
result(P3, VMS["app01"][0] - 15, 470, True, "hello from vm-app-01")

# 4 web to db :5432 on the low lane
path(P4, f"M{wx} {wy + VMH / 2} L{wx} {LOW} L{dx_} {LOW} L{dx_} {dy_ + VMH / 2}", RED)
request(P4, (wx, LOW), (dx_ - 70, LOW), ":5432")
hit(P4, "db", 2, RED)
result(P4, VMS["db01"][0] - 15, 520, False, "timed out: nsg-db 4000 deny")

# 5 app-01 to db :5432
path(P5, f"M{a1x + VMW / 2} {a1y} L{dx_ - VMW / 2} {dy_}", GREEN)
request(P5, (a1x + VMW / 2, a1y), (dx_ - VMW / 2 - PILL_W / 2 + 6, dy_), ":5432")
hit(P5, "db", 0, GREEN)
result(P5, VMS["db01"][0] - 15, 470, True, "hello from vm-db-01")

# 6 app-01 to app-02, same subnet
path(P6, f"M{a1x} {a1y + VMH / 2} L{a2x} {a2y - VMH / 2}", RED)
request(P6, (a1x, a1y + VMH / 2 + 18), (a2x, a2y - VMH / 2 - 24), ":8080")
hit(P6, "app", 2, RED)
result(P6, VMS["app02"][0] - 15, 646, False, "timed out: nsg-app 4000 deny")

# 7 control: web to app-02 :8080
path(P7, f"M{wx + VMW / 2} {wy + 20} L{a2x - VMW / 2} {a2y}", GREEN)
request(P7, (wx + VMW / 2, wy + 20), (a2x - VMW / 2 - PILL_W / 2 + 6, a2y), ":8080")
hit(P7, "app", 0, GREEN)
result(P7, VMS["app02"][0] - 15, 646, True, "hello from vm-app-02")

# 8 rule deleted: web to db again
path(P8, f"M{wx} {wy + VMH / 2} L{wx} {LOW} L{dx_} {LOW} L{dx_} {dy_ + VMH / 2}", AMBER)
request(P8, (wx, LOW), (dx_, LOW), ":5432")
hit(P8, "db", 3, AMBER)
result(P8, VMS["db01"][0] - 15, 520, True, "hello from vm-db-01 (65000)", warn=True)

# bottom caption bar: fuller explanation per phase
CAPS = [
    (P1, GREEN, "nsg-web 110:", "port 80 from the Internet service tag. The front door is the only tier with a public IP."),
    (P2, RED, "Not the NSG:", "10.70.x.x is private. The internet cannot even address app or db; the request never reached Azure."),
    (P3, GREEN, "nsg-app 100:", "8080 from snet-web. Rules are read from the lowest number up; the first match wins."),
    (P4, RED, "nsg-db 4000:", "no allow rule matched web, so the custom deny caught it before the default allow at 65000."),
    (P5, GREEN, "nsg-db 100:", "5432 from snet-app. Matched first, so 4000 is never reached."),
    (P6, RED, "nsg-app 4000:", "a subnet NSG is enforced on every NIC, so neighbours are filtered too. IP flow verify named this rule."),
    (P7, GREEN, "Control test:", "same VM, same port, different source. The block in step 6 came from the NSG alone."),
    (P8, AMBER, "AllowVnetInBound:", "with 4000 gone, the default 65000 lets any VNet address in. One deleted rule, flat network."),
]
add(f'<rect x="24" y="{H - 136}" width="{W - 48}" height="48" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, lead, rest in CAPS:
    add(f'<text class="{win(span)} t" x="44" y="{H - 106}" font-size="14"><tspan font-weight="800" style="fill:{hue}">{lead}</tspan> {rest}</text>')

add(f'<text class="t" x="{W / 2}" y="{H - 54}" font-size="13" text-anchor="middle" style="fill:{ICE}">'
    f'<tspan font-weight="700" style="fill:{AMBER}">A subnet blocks nothing on its own.</tspan> '
    f'Every NSG starts with AllowVnetInBound; tiers exist only once a deny rule sits above it.</text>')
add(f'<text class="t" x="{W / 2}" y="{H - 30}" font-size="11.5" text-anchor="middle" style="fill:{SLATE_L}">'
    f'NSGs are stateful: replies to an allowed connection go back out without a rule. Shield on each VM = rules enforced at its NIC.</text>')

defs = f'''<defs>
<pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0 H0 V48" fill="none" stroke="{GRID}" stroke-width="1"/></pattern>
<filter id="glowC" x="-80%" y="-80%" width="260%" height="260%"><feDropShadow dx="0" dy="0" stdDeviation="4" flood-color="{CYAN}" flood-opacity="0.6"/></filter>
<filter id="glowW" x="-20%" y="-80%" width="140%" height="260%"><feDropShadow dx="0" dy="0" stdDeviation="3" flood-color="{WHITE}" flood-opacity="0.35"/></filter>
</defs>'''

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="A VNet with web, app and db subnets, each with its own NSG. The internet reaches the web VM on port 80. '
       f'A private app address cannot be reached from home. Web reaches app on 8080 but not the database; app reaches the database on 5432. '
       f'Two app VMs in the same subnet are blocked from each other by the subnet NSG. Web still reaches the second app VM, proving it is healthy. '
       f'Deleting the deny rule on the database NSG lets web reach the database through the default AllowVnetInBound rule.">'
       f'<title>Three tiers, three guards</title>'
       f'<style>{"".join(css)}</style>{defs}' + "".join(body) + '</svg>')
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg), "bytes")
