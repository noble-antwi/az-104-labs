"""Builds 08-hub-spoke-bastion/diagrams/hub-spoke-flow.svg: an animated view of lab 08.
A hub with Bastion, two peered spokes with one VM each. Six phases in order:
Bastion to branch, Bastion to treasury, branch to treasury (dropped: no route),
a control test on treasury, the fix (a direct spoke peering adds a route),
and branch to treasury again. Branch's effective routes sit on the left, and
the route that decides each request lights up.

Each phase has a short caption at the TOP that changes exactly when the
movement it describes happens. Dark Biira colourway, CSS animation only.

Usage: python lab08_hub_spoke.py <output.svg>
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
# VNet colours are identity only; green, red and amber are kept for outcomes.
T_HUB, T_BR, T_TR = "#2DD4E8", "#60A5FA", "#F0ABFC"
FONT = "Segoe UI, -apple-system, Helvetica, Arial, sans-serif"
MONO = "Cascadia Mono, Consolas, Menlo, monospace"

W, H = 1200, 910
CYCLE = 48  # 8 seconds a step: long enough to read every caption
N = 6
PH = [(round(i * 0.164, 3), round((i + 1) * 0.164, 3)) for i in range(N)]
PH[-1] = (PH[-1][0], 0.985)
P1, P2, P3, P4, P5, P6 = PH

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


def after(span, frac=0.5):
    """The result part of a phase: from the moment the request arrives."""
    return (at(span, frac), span[1])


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
add(f'<text class="t" x="96" y="42" font-size="24" font-weight="700" style="fill:{WHITE}">One hub, two spokes: does the hub connect the spokes to each other?</text>')
add(f'<text class="t" x="96" y="70" font-size="14" style="fill:{CYAN_SOFT}">az-104-labs &#183; lab 08 hub and spoke with Bastion &#183; VNet peering, effective routes, Bastion Basic</text>')
add(f'<rect x="0" y="92" width="{W}" height="2" fill="{CYAN}" opacity="0.9"/>')

# TOP caption strip: one short line per phase, switching with the movement
TOPS = [
    (P1, GREEN, "1  Browser to Bastion in the hub, then SSH to vm-branch-01 over peering"),
    (P2, GREEN, "2  The same Bastion reaches vm-treasury-01: one Bastion serves every peered spoke"),
    (P3, RED, "3  vm-branch-01 to vm-treasury-01 on 8080: no route, dropped (exit 28)"),
    (P4, GREEN, "4  Control: treasury answers its own listener, so step 3 was routing, not a broken VM"),
    (P5, AMBER, "5  The fix: peer branch and treasury directly, and a 10.82 route appears"),
    (P6, GREEN, "6  vm-branch-01 to vm-treasury-01 again: hello from vm-treasury-01 (exit 0)"),
]
add(f'<rect x="24" y="106" width="{W - 48}" height="42" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, text in TOPS:
    add(f'<g class="{win(span)}"><rect x="24" y="106" width="6" height="42" rx="3" fill="{hue}"/>'
        f'<text class="t" x="{W / 2}" y="133" font-size="16" font-weight="700" text-anchor="middle" style="fill:{hue}">{text}</text></g>')

# you (browser)
BX, BY, BW, BH = 24, 196, 220, 120
add(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="14" fill="{PANEL}" stroke="{SLATE_L}" stroke-width="1.4"/>')
add(f'<text class="t" x="{BX + 16}" y="{BY + 30}" font-size="15.5" font-weight="800" style="fill:{WHITE}">You (browser)</text>')
add(f'<text class="t" x="{BX + 16}" y="{BY + 54}" font-size="11.5" style="fill:{SLATE_L}">HTTPS 443 to Bastion</text>')
add(f'<text class="t" x="{BX + 16}" y="{BY + 74}" font-size="11.5" style="fill:{SLATE_L}">no VM has a public IP;</text>')
add(f'<text class="t" x="{BX + 16}" y="{BY + 92}" font-size="11.5" style="fill:{SLATE_L}">the terminal runs in a tab</text>')

# hub VNet
HX, HY, HW, HH = 300, 168, 876, 196
add(f'<rect x="{HX}" y="{HY}" width="{HW}" height="{HH}" rx="16" fill="{PANEL}" stroke="{T_HUB}" stroke-width="1.6"/>')
add(f'<text class="t" x="{HX + 18}" y="{HY + 26}" font-size="14" font-weight="800" style="fill:{T_HUB}">vnet-hub &#183; 10.80.0.0/16</text>')
BAX, BAY, BAW, BAH = 330, 208, 380, 130
add(f'<rect x="{BAX}" y="{BAY}" width="{BAW}" height="{BAH}" rx="12" fill="{NAVY}" stroke="{T_HUB}" stroke-width="1.3"/>')
add(f'<text class="t" x="{BAX + 16}" y="{BAY + 28}" font-size="14.5" font-weight="800" style="fill:{WHITE}">bas-hub &#183; Bastion Basic</text>')
add(f'<text class="t m" x="{BAX + 16}" y="{BAY + 52}" font-size="11" style="fill:{SLATE_L}">AzureBastionSubnet 10.80.1.0/26</text>')
add(f'<text class="t m" x="{BAX + 16}" y="{BAY + 72}" font-size="11" style="fill:{SLATE_L}">bas-hub-ip: zones 1, 2, 3</text>')
add(f'<text class="t" x="{BAX + 16}" y="{BAY + 100}" font-size="11.5" style="fill:{SLATE_L}">the only public IP in the lab</text>')
add(f'<rect x="900" y="{BAY}" width="250" height="{BAH}" rx="12" fill="{NAVY}" stroke="{SLATE_D}" stroke-width="1.3"/>')
add(f'<text class="t" x="916" y="{BAY + 28}" font-size="14" font-weight="800" style="fill:{WHITE}">snet-shared</text>')
add(f'<text class="t m" x="916" y="{BAY + 52}" font-size="11" style="fill:{SLATE_L}">10.80.0.0/24</text>')
add(f'<text class="t" x="916" y="{BAY + 78}" font-size="11.5" style="fill:{SLATE_L}">empty: where a hub</text>')
add(f'<text class="t" x="916" y="{BAY + 96}" font-size="11.5" style="fill:{SLATE_L}">firewall would live</text>')

# spokes
SY, SH, SW = 470, 220, 380
SPOKES = {
    "br": (300, T_BR, "vnet-spoke-branch &#183; 10.81.0.0/16", "vm-branch-01", "10.81.1.4 &#183; :8080"),
    "tr": (796, T_TR, "vnet-spoke-treasury &#183; 10.82.0.0/16", "vm-treasury-01", "10.82.1.4 &#183; :8080"),
}
VMW, VMH, VMY = 320, 84, 530
for key, (x, hue, title, vm, sub) in SPOKES.items():
    add(f'<rect x="{x}" y="{SY}" width="{SW}" height="{SH}" rx="16" fill="{PANEL}" stroke="{hue}" stroke-width="1.6"/>')
    add(f'<text class="t" x="{x + 18}" y="{SY + 26}" font-size="14" font-weight="800" style="fill:{hue}">{title}</text>')
    add(f'<rect x="{x + 30}" y="{VMY}" width="{VMW}" height="{VMH}" rx="12" fill="{NAVY}" stroke="{hue}" stroke-width="1.3"/>')
    add(f'<text class="t" x="{x + 46}" y="{VMY + 32}" font-size="14.5" font-weight="800" style="fill:{WHITE}">{vm}</text>')
    add(f'<text class="t m" x="{x + 46}" y="{VMY + 56}" font-size="11" style="fill:{SLATE_L}">{sub} &#183; no public IP</text>')


def vm_centre(key):
    x = SPOKES[key][0]
    return x + 30 + VMW / 2, VMY + VMH / 2


# hub to spoke peerings: always there (violet = peering)
for x, lx in ((560, 572), (1036, 1048)):
    add(f'<line x1="{x}" y1="{HY + HH}" x2="{x}" y2="{SY}" stroke="{VIOLET}" stroke-width="3"/>')
    add(f'<text class="t" x="{lx}" y="{(HY + HH + SY) / 2 + 4}" font-size="12" font-weight="700" style="fill:{VIOLET}">peering</text>')

# the fix: a direct spoke peering, from phase 5 on
FIX_Y = VMY + VMH + 58
add(f'<g class="{win((P5[0] + 0.01, 0.985))}">'
    f'<line x1="{300 + SW}" y1="{FIX_Y}" x2="796" y2="{FIX_Y}" stroke="{VIOLET}" stroke-width="3"/>'
    f'<text class="t" x="{(300 + SW + 796) / 2}" y="{FIX_Y + 22}" font-size="12" font-weight="700" text-anchor="middle" style="fill:{VIOLET}">direct peering</text></g>')

# branch's effective routes
RX, RY, RW = 24, 420, 250
ROUTES = [
    ("10.81.0.0/16", "VnetLocal", SLATE_L),
    ("10.80.0.0/16", "VNetPeering", VIOLET),
    ("10.82.0.0/16", "VNetPeering", VIOLET),
    ("10.0.0.0/8", "None (drop)", RED),
]
R_Y0, R_DY = RY + 58, 26
add(f'<rect x="{RX}" y="{RY}" width="{RW}" height="{R_Y0 - RY + len(ROUTES) * R_DY + 10}" rx="12" fill="{PANEL}" stroke="{T_BR}" stroke-width="1.3"/>')
add(f'<text class="t" x="{RX + 14}" y="{RY + 24}" font-size="13" font-weight="800" style="fill:{T_BR}">vm-branch-01 effective routes</text>')
add(f'<text class="t" x="{RX + 14}" y="{RY + 42}" font-size="11" style="fill:{SLATE_L}">what the NIC actually uses</text>')


def route_y(i):
    return R_Y0 + i * R_DY


for i, (prefix, hop, hue) in enumerate(ROUTES):
    y = route_y(i)
    cls = f' class="{win((P5[0] + 0.01, 0.985))}"' if i == 2 else ""
    add(f'<g{cls}><text class="t m" x="{RX + 14}" y="{y + 12}" font-size="11.5" style="fill:{ICE}">{prefix}</text>'
        f'<text class="t m" x="{RX + 134}" y="{y + 12}" font-size="11.5" font-weight="700" style="fill:{hue}">{hop}</text></g>')
# before the fix the 10.82 line is missing: say so in its place
add(f'<g class="{win((0, P5[0] + 0.01))}"><text class="t" x="{RX + 14}" y="{route_y(2) + 12}" font-size="11.5" font-style="italic" style="fill:{SLATE_D}">(no 10.82 route)</text></g>')


def hit(span, i, hue, frac=0.5):
    """Highlights the route that decided a request, from the moment it applies."""
    y = route_y(i)
    add(f'<g class="{win(after(span, frac))}"><rect x="{RX + 6}" y="{y - 6}" width="{RW - 12}" height="24" rx="6" fill="none" stroke="{hue}" stroke-width="2" filter="url(#glowW)"/></g>')


PILL_W, PILL_H = 110, 28


def request(span, start, end, label, travel=0.5):
    """A pill that travels from start (x, y) to end (x, y), both pill centres."""
    sx, sy = start
    ex, ey = end
    cls = mover(span, ex - sx, ey - sy, travel)
    add(f'<g class="{cls}"><rect x="{sx - PILL_W / 2}" y="{sy - PILL_H / 2}" width="{PILL_W}" height="{PILL_H}" rx="14" fill="{WHITE}" filter="url(#glowC)"/>'
        f'<text class="t" x="{sx}" y="{sy + 5}" font-size="12" font-weight="800" text-anchor="middle" style="fill:{NAVY}">{label}</text></g>')


def result(span, x, y, ok, text, w=300, frac=0.5, warn=False):
    hue, dark = (AMBER, AMBER_D) if warn else ((GREEN, GREEN_D) if ok else (RED, RED_D))
    add(f'<g class="{win(after(span, frac))}"><rect x="{x}" y="{y}" width="{w}" height="28" rx="9" fill="{dark}" stroke="{hue}" stroke-width="1.3"/>'
        f'<text class="t m" x="{x + w / 2}" y="{y + 19}" font-size="11.5" font-weight="700" text-anchor="middle" style="fill:{hue}">{text}</text></g>')


def path(span, d, hue):
    add(f'<g class="{win(span)}"><path d="{d}" fill="none" stroke="{hue}" stroke-width="2" stroke-dasharray="4 6" opacity="0.85"/></g>')


def ssh(span, vm_key, via_x):
    """Browser to Bastion, then Bastion down through the peering to the VM."""
    vx, vy = vm_centre(vm_key)
    leg = at(span, 0.42)
    y0 = BAY + 40
    path(span, f"M{BX + BW} {y0} L{BAX} {y0}", GREEN)
    path(span, f"M{via_x} {BAY + BAH} L{via_x} {VMY}", GREEN)
    request((span[0], leg), (BX + BW + 10, y0), (BAX - PILL_W / 2 - 4, y0), "HTTPS 443", travel=0.8)
    request((leg, span[1]), (via_x, BAY + BAH + 20), (via_x, SY - 20), "SSH :22", travel=0.55)


bx, by = vm_centre("br")
tx, ty = vm_centre("tr")

# 1 Bastion to branch (route 10.80 lets the reply back)
ssh(P1, "br", 470)
result(P1, 330, VMY + VMH + 8, True, "azureuser@vm-branch-01", w=320, frac=0.75)

# 2 Bastion to treasury, down the right-hand side of the Bastion card
path(P2, f"M{BAX + BAW} {BAY + BAH - 20} L{860} {BAY + BAH - 20} L{860} {VMY}", GREEN)
y0 = BAY + 40
path(P2, f"M{BX + BW} {y0} L{BAX} {y0}", GREEN)
request((P2[0], at(P2, 0.42)), (BX + BW + 10, y0), (BAX - PILL_W / 2 - 4, y0), "HTTPS 443", travel=0.8)
request((at(P2, 0.42), P2[1]), (860, BAY + BAH + 20), (860, SY - 20), "SSH :22", travel=0.55)
result(P2, 826, VMY + VMH + 8, True, "azureuser@vm-treasury-01", w=320, frac=0.75)

# 3 branch to treasury: dropped at branch's own edge, decided by 10.0.0.0/8 None
path(P3, f"M{bx + VMW / 2} {by} L{300 + SW} {by}", RED)
request(P3, (bx + VMW / 2 - 10, by), (300 + SW - PILL_W / 2 - 10, by), "10.82.1.4:8080")
add(f'<g class="{win(after(P3))}"><rect x="{300 + SW - 6}" y="{by - 30}" width="12" height="60" rx="4" fill="{RED_D}" stroke="{RED}"/></g>')
hit(P3, 3, RED)
result(P3, 330, VMY + VMH + 8, False, "exit code 28: timed out", w=320)

# 4 control: treasury answers itself
add(f'<g class="{win(after(P4, 0.2))}"><rect x="{SPOKES["tr"][0] + 24}" y="{VMY - 6}" width="{VMW + 12}" height="{VMH + 12}" rx="15" fill="none" stroke="{GREEN}" stroke-width="2" filter="url(#glowW)"/></g>')
result(P4, 826, VMY + VMH + 8, True, "hello from vm-treasury-01", w=320, frac=0.3)

# 5 the fix: the direct peering appears and so does the 10.82 route
hit(P5, 2, AMBER, frac=0.15)
result(P5, RX, route_y(4) + 14, True, "new route: 10.82.0.0/16", w=RW, frac=0.15, warn=True)

# 6 branch to treasury again: across the direct peering
path(P6, f"M{bx} {VMY + VMH} L{bx} {FIX_Y} L{tx} {FIX_Y} L{tx} {VMY + VMH}", GREEN)
request(P6, (bx, FIX_Y), (tx, FIX_Y), "10.82.1.4:8080")
hit(P6, 2, GREEN)
result(P6, 826, VMY + VMH + 8, True, "exit 0: hello from vm-treasury-01", w=320)

# step tracker: the current step lights up, finished steps get a tick, and a
# bar fills across the whole loop, so a viewer always knows where they are
STEPS = ["Bastion → branch", "Bastion → treasury", "branch → treasury", "Control test", "The fix", "Retry"]
HUES = [GREEN, GREEN, RED, GREEN, AMBER, GREEN]
TL_Y, TL_H, TL_GAP = 712, 34, 8
seg_w = (W - 48 - TL_GAP * (N - 1)) / N
for i, (span, label, hue) in enumerate(zip(PH, STEPS, HUES)):
    x = 24 + i * (seg_w + TL_GAP)
    add(f'<rect x="{x}" y="{TL_Y}" width="{seg_w}" height="{TL_H}" rx="9" fill="{PANEL}" stroke="{EDGE}"/>')
    add(f'<text class="t" x="{x + 14}" y="{TL_Y + 22}" font-size="12" style="fill:{SLATE_L}"><tspan font-weight="800">{i + 1}</tspan>  {label}</text>')
    # current step
    add(f'<g class="{win(span)}"><rect x="{x}" y="{TL_Y}" width="{seg_w}" height="{TL_H}" rx="9" fill="{NAVY}" stroke="{hue}" stroke-width="1.8"/>'
        f'<text class="t" x="{x + 14}" y="{TL_Y + 22}" font-size="12" font-weight="700" style="fill:{hue}"><tspan font-weight="800">{i + 1}</tspan>  {label}</text></g>')
    # finished step: a tick (a cross for the blocked test), until the loop restarts
    if i < N - 1:
        add(f'<g class="{win((span[1], 0.985))}"><text class="t" x="{x + seg_w - 22}" y="{TL_Y + 22}" font-size="13" font-weight="800" style="fill:{hue}">{"✕" if hue == RED else "✓"}</text></g>')
css.append(f"@keyframes prog{{0%{{transform:scaleX(0)}}98.5%{{transform:scaleX(1)}}100%{{transform:scaleX(1)}}}}"
           f".prog{{animation:prog {CYCLE}s linear infinite;transform-origin:24px 0px}}")
add(f'<rect x="24" y="{TL_Y + TL_H + 6}" width="{W - 48}" height="3" rx="1.5" fill="{EDGE}"/>')
add(f'<rect class="anim prog" x="24" y="{TL_Y + TL_H + 6}" width="{W - 48}" height="3" rx="1.5" fill="{CYAN}" opacity="0.8"/>')

# bottom caption bar: fuller explanation per phase
CAPS = [
    (P1, GREEN, "Bastion Basic:", "the browser talks HTTPS to Bastion's public IP; Bastion talks SSH to 10.81.1.4 over the hub peering."),
    (P2, GREEN, "Peered to the hub:", "treasury is a direct neighbour of the hub too, so the same Bastion reaches it."),
    (P3, RED, "10.0.0.0/8 None:", "branch has routes to its own VNet and the hub only. 10.82 matches nothing better, so it is dropped."),
    (P4, GREEN, "Control test:", "the VM is healthy. Nothing was wrong with treasury; branch simply had no path to it."),
    (P5, AMBER, "One peering, one route:", "a peering adds a route to its own neighbour, never to the neighbour's neighbours."),
    (P6, GREEN, "Fixed, but it does not scale:", "every pair of spokes needs its own peering: 20 spokes need 190. Real hubs route through a firewall."),
]
add(f'<rect x="24" y="{H - 136}" width="{W - 48}" height="48" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, lead, rest in CAPS:
    add(f'<text class="{win(span)} t" x="44" y="{H - 106}" font-size="14"><tspan font-weight="800" style="fill:{hue}">{lead}</tspan> {rest}</text>')

add(f'<text class="t" x="{W / 2}" y="{H - 54}" font-size="13" text-anchor="middle" style="fill:{ICE}">'
    f'<tspan font-weight="700" style="fill:{AMBER}">Peering is not transitive.</tspan> '
    f'The hub connects each spoke to itself, not to each other.</text>')
add(f'<text class="t" x="{W / 2}" y="{H - 30}" font-size="11.5" text-anchor="middle" style="fill:{SLATE_L}">'
    f'Violet lines = peerings. Each peering is two links, one on each VNet. Ranges must not overlap.</text>')

defs = f'''<defs>
<pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0 H0 V48" fill="none" stroke="{GRID}" stroke-width="1"/></pattern>
<filter id="glowC" x="-80%" y="-80%" width="260%" height="260%"><feDropShadow dx="0" dy="0" stdDeviation="4" flood-color="{CYAN}" flood-opacity="0.6"/></filter>
<filter id="glowW" x="-20%" y="-80%" width="140%" height="260%"><feDropShadow dx="0" dy="0" stdDeviation="3" flood-color="{WHITE}" flood-opacity="0.35"/></filter>
</defs>'''

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="A hub VNet with Azure Bastion and two spoke VNets, each peered to the hub. Bastion reaches the VM in each spoke over peering. '
       f'The branch VM cannot reach the treasury VM: its route table has no route to 10.82.0.0/16, so the request is dropped. '
       f'Treasury answers its own listener, proving it is healthy. Peering the two spokes directly adds the route, and branch then reaches treasury.">'
       f'<title>One hub, two spokes</title>'
       f'<style>{"".join(css)}</style>{defs}' + "".join(body) + '</svg>')
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg), "bytes")
