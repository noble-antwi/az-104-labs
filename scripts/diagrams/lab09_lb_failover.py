"""Builds 09-load-balancer-failover/diagrams/lb-failover-flow.svg: an animated view of lab 09.
A customer's curl loop, a Standard public load balancer, and two web VMs in
zones 1 and 2. Six phases, from the lab's real results:
both healthy, lab-web stopped on vm-web-01 (requests lost before the next
probe), the probe pulls it out, lab-web restarted (no traffic until a probe
passes), the probe adds it back, and the NSG trap (customers blocked while the
probe still says healthy).

Each phase has a short caption at the TOP that changes exactly when its
movement happens, a step tracker along the bottom, and 8 seconds a step.
Lab 09 has its own light "paper" colourway, so it does not look like labs 01-08.

Usage: python lab09_lb_failover.py <output.svg>
"""
import sys

OUT = sys.argv[1]

BG, GRID = "#F4EFE6", "#E8E0D1"
PANEL, EDGE, SOFT = "#FFFFFF", "#D8CFBE", "#FBF8F2"
INK, MUTED, FAINT = "#1F2733", "#5F6878", "#A3A9B4"
LB, LB_SOFT = "#4338CA", "#E0E7FF"        # the load balancer: indigo
PROBE = "#0369A1"                          # health probe: deep sky
VM1, VM2 = "#0F766E", "#C2410C"            # identity only: teal and burnt orange
GREEN, GREEN_D = "#15803D", "#DCFCE7"
RED, RED_D = "#DC2626", "#FEE2E2"
AMBER, AMBER_D = "#B45309", "#FEF3C7"
FONT = "Segoe UI, -apple-system, Helvetica, Arial, sans-serif"
MONO = "Cascadia Mono, Consolas, Menlo, monospace"

W, H = 1200, 910
CYCLE = 48  # 8 seconds a step
N = 6
PH = [(round(i * 0.164, 3), round((i + 1) * 0.164, 3)) for i in range(N)]
PH[-1] = (PH[-1][0], 0.985)
P1, P2, P3, P4, P5, P6 = PH

css = [f"""
.t{{font-family:{FONT};fill:{INK}}}
.m{{font-family:{MONO}}}
@media (prefers-reduced-motion: reduce){{ .anim{{animation:none!important;opacity:1!important;transform:none!important}} }}
@keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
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


def mover(span, dx, dy, travel=0.85):
    """Slides by (dx, dy) during the first part of span, holds, visible only in span."""
    _n[0] += 1
    name = f"mv{_n[0]}"
    a, b = span
    mid = a + (b - a) * travel
    t0, t1 = "translate(0px,0px)", f"translate({dx}px,{dy}px)"
    kf = (f"0%{{opacity:0;transform:{t0}}}"
          f"{pct(max(a - 0.001, 0))}{{opacity:0;transform:{t0}}}"
          f"{pct(a + 0.004)}{{opacity:1;transform:{t0}}}"
          f"{pct(mid)}{{opacity:1;transform:{t1}}}"
          f"{pct(b - 0.002)}{{opacity:1;transform:{t1}}}"
          f"{pct(b + 0.002)}{{opacity:0;transform:{t1}}}"
          f"100%{{opacity:0;transform:{t1}}}")
    css.append(f"@keyframes {name}{{{kf}}}.{name}{{animation:{name} {CYCLE}s cubic-bezier(.45,.05,.35,1) infinite}}")
    return f"anim {name}"


def at(span, frac):
    a, b = span
    return a + (b - a) * frac


body = []
add = body.append

add(f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>')
add(f'<rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>')

# masthead: a split-arrow mark (one in, two out) for "load balancer"
add(f'<g transform="translate(50 50)">'
    f'<circle r="25" fill="{LB}"/>'
    f'<path d="M-13 0 H-2 M-2 0 L11 -10 M-2 0 L11 10" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/>'
    f'<circle cx="12" cy="-10" r="3.4" fill="#fff"/><circle cx="12" cy="10" r="3.4" fill="#fff"/></g>')
add(f'<text class="t" x="92" y="42" font-size="24" font-weight="700">Two web VMs behind a load balancer: what happens when one dies?</text>')
add(f'<text class="t" x="92" y="70" font-size="14" style="fill:{MUTED}">az-104-labs &#183; lab 09 load balancer failover &#183; Standard public LB, HTTP health probe, zones 1 and 2</text>')
add(f'<rect x="24" y="90" width="{W - 48}" height="3" rx="1.5" fill="{LB}"/>')

# TOP caption strip
TOPS = [
    (P1, GREEN, "1  Both VMs healthy: each new connection is hashed to one of them"),
    (P2, RED, "2  lab-web stopped on vm-web-01: requests hashed to it get no reply"),
    (P3, AMBER, "3  The next probe fails, so vm-web-01 leaves the pool: about 4 s after the stop"),
    (P4, GREEN, "4  lab-web started again: still no traffic for vm-web-01 until a probe passes"),
    (P5, GREEN, "5  The probe gets 200 OK and vm-web-01 is back, about 6 s later, nothing lost"),
    (P6, RED, "6  The trap: an NSG deny blocks customers, yet the probe still says healthy"),
]
add(f'<rect x="24" y="106" width="{W - 48}" height="42" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, text in TOPS:
    add(f'<g class="{win(span)}"><rect x="24" y="106" width="7" height="42" rx="3" fill="{hue}"/>'
        f'<text class="t" x="{W / 2}" y="133" font-size="16" font-weight="700" text-anchor="middle" style="fill:{hue}">{text}</text></g>')

# ---------------------------------------------------------------- customer
CX, CY, CW, CH = 24, 272, 210, 92
REQ_Y = CY + CH / 2
add(f'<rect x="{CX}" y="{CY}" width="{CW}" height="{CH}" rx="14" fill="{PANEL}" stroke="{INK}" stroke-width="1.4" filter="url(#lift)"/>')
add(f'<text class="t" x="{CX + 16}" y="{CY + 30}" font-size="15.5" font-weight="800">Customer (internet)</text>')
add(f'<text class="t m" x="{CX + 16}" y="{CY + 54}" font-size="11" style="fill:{MUTED}">curl loop, every 0.5 s</text>')
add(f'<text class="t" x="{CX + 16}" y="{CY + 74}" font-size="11.5" style="fill:{MUTED}">one public IP, two VMs behind it</text>')

# the customer's terminal: the real lines from the lab, per phase
TX, TY, TW, TH = 24, 384, 210, 154
add(f'<rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="12" fill="{INK}"/>')
add(f'<circle cx="{TX + 16}" cy="{TY + 16}" r="4" fill="#FF5F57"/><circle cx="{TX + 30}" cy="{TY + 16}" r="4" fill="#FEBC2E"/><circle cx="{TX + 44}" cy="{TY + 16}" r="4" fill="#28C840"/>')
add(f'<text class="t m" x="{TX + 58}" y="{TY + 20}" font-size="10.5" style="fill:{FAINT}">curl loop (UTC)</text>')
LINE_Y = [TY + 50, TY + 74]


def term_line(row, start, end, stamp, text, ok):
    hue = "#86EFAC" if ok else "#FCA5A5"
    add(f'<g class="{win((start, end))}"><text class="t m" x="{TX + 12}" y="{LINE_Y[row]}" font-size="11" style="fill:{FAINT}">{stamp}</text>'
        f'<text class="t m" x="{TX + 72}" y="{LINE_Y[row]}" font-size="11" font-weight="700" style="fill:{hue}">{text}</text></g>')


# ---------------------------------------------------------------- load balancer
LX, LY, LW, LH = 300, 170, 310, 520
add(f'<rect x="{LX}" y="{LY}" width="{LW}" height="{LH}" rx="16" fill="{SOFT}" stroke="{LB}" stroke-width="1.8" filter="url(#lift)"/>')
add(f'<text class="t" x="{LX + 18}" y="{LY + 28}" font-size="15" font-weight="800" style="fill:{LB}">lb-web &#183; Standard, public</text>')


def card(y, h, title, lines, hue=LB):
    add(f'<rect x="{LX + 16}" y="{y}" width="{LW - 32}" height="{h}" rx="10" fill="{PANEL}" stroke="{hue}" stroke-width="1.1"/>')
    add(f'<text class="t" x="{LX + 30}" y="{y + 24}" font-size="13.5" font-weight="800">{title}</text>')
    for k, line in enumerate(lines):
        add(f'<text class="t m" x="{LX + 30}" y="{y + 44 + k * 17}" font-size="10.5" style="fill:{MUTED}">{line}</text>')


FE_Y, RULE_Y, PR_Y, POOL_Y = 206, 282, 358, 446
card(FE_Y, 64, "fe-web &#183; pip-lb-web", ["Standard static IP, zones 1, 2, 3"])
card(RULE_Y, 64, "rule-http &#183; TCP 80 &#8594; 80", ["5-tuple hash, no persistence"])
card(PR_Y, 72, "probe-http &#183; HTTP GET /", ["every 5 s, threshold 1", "needs 200 OK, not just an open port"], hue=PROBE)
add(f'<rect x="{LX + 16}" y="{POOL_Y}" width="{LW - 32}" height="166" rx="10" fill="{PANEL}" stroke="{LB}" stroke-width="1.1"/>')
add(f'<text class="t" x="{LX + 30}" y="{POOL_Y + 24}" font-size="13.5" font-weight="800">pool-web &#183; by NIC</text>')
add(f'<text class="t" x="{LX + 30}" y="{POOL_Y + 42}" font-size="11" style="fill:{MUTED}">who gets new connections</text>')
ROW_Y = {1: POOL_Y + 74, 2: POOL_Y + 118}


def pool_row(vm, hue_id, spans_in, spans_out, label_in="in rotation", label_out="out: probe failed"):
    y = ROW_Y[vm]
    add(f'<rect x="{LX + 30}" y="{y - 22}" width="{LW - 60}" height="36" rx="8" fill="{SOFT}" stroke="{EDGE}"/>')
    add(f'<text class="t" x="{LX + 44}" y="{y + 1}" font-size="13" font-weight="800" style="fill:{hue_id}">vm-web-0{vm}</text>')
    if spans_in:
        add(f'<g class="{win(*spans_in)}"><circle cx="{LX + 152}" cy="{y - 4}" r="6" fill="{GREEN}"/>'
            f'<text class="t" x="{LX + 164}" y="{y + 1}" font-size="12" font-weight="700" style="fill:{GREEN}">{label_in}</text></g>')
    if spans_out:
        add(f'<g class="{win(*spans_out)}"><circle cx="{LX + 152}" cy="{y - 4}" r="6" fill="{RED}"/>'
            f'<text class="t" x="{LX + 164}" y="{y + 1}" font-size="12" font-weight="700" style="fill:{RED}">{label_out}</text></g>')


# key moments, from the lab's timings
T_STOP = at(P2, 0.12)   # 21:04:28 lab-web stopped
T_DOWN = at(P3, 0.32)   # probe fails, vm-web-01 out
T_START = at(P4, 0.12)  # 21:10:19 lab-web started
T_UP = at(P5, 0.32)     # probe passes, vm-web-01 back (21:10:25)

pool_row(1, VM1, [(0, T_DOWN), (T_UP, P6[0])], [(T_DOWN, T_UP)])
pool_row(2, VM2, [(0, P6[0])], [])
# in phase 6 both rows read "healthy (100)": the probe's view
for vm in (1, 2):
    y = ROW_Y[vm]
    add(f'<g class="{win((P6[0], 0.985))}"><circle cx="{LX + 152}" cy="{y - 4}" r="6" fill="{GREEN}"/>'
        f'<text class="t" x="{LX + 164}" y="{y + 1}" font-size="12" font-weight="700" style="fill:{GREEN}">healthy (100)</text></g>')
add(f'<g class="{win((at(P6, 0.45), 0.985))}"><rect x="{LX + 24}" y="{ROW_Y[1] - 27}" width="{LW - 48}" height="93" rx="10" fill="none" stroke="{AMBER}" stroke-width="2.2" stroke-dasharray="6 4"/>'
    f'<text class="t" x="{LX + LW / 2}" y="{POOL_Y + 160}" font-size="11.5" font-weight="700" text-anchor="middle" style="fill:{AMBER}">healthy here, unreachable for customers</text></g>')

# ---------------------------------------------------------------- VNet, NSG, zones
VX, VY, VW, VH = 680, 170, 496, 430
add(f'<rect x="{VX}" y="{VY}" width="{VW}" height="{VH}" rx="16" fill="{SOFT}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="2 0" filter="url(#lift)"/>')
add(f'<text class="t" x="{VX + 18}" y="{VY + 26}" font-size="14" font-weight="800">vnet-lab-lb &#183; snet-web 10.90.1.0/24</text>')
NX, NW, NY, NH = VX + 14, 34, VY + 44, VH - 58
add(f'<rect x="{NX}" y="{NY}" width="{NW}" height="{NH}" rx="8" fill="{GREEN_D}" stroke="{GREEN}" stroke-width="1.2"/>')
add(f'<text class="t" transform="translate({NX + 22} {NY + NH / 2}) rotate(-90)" font-size="12" font-weight="700" text-anchor="middle" style="fill:{GREEN}">nsg-web: allow 80 from Internet</text>')
add(f'<g class="{win((at(P6, 0.04), 0.985))}"><rect x="{NX}" y="{NY}" width="{NW}" height="{NH}" rx="8" fill="{RED_D}" stroke="{RED}" stroke-width="2"/>'
    f'<text class="t" transform="translate({NX + 22} {NY + NH / 2}) rotate(-90)" font-size="12" font-weight="800" text-anchor="middle" style="fill:{RED}">nsg-web: DENY 80 from Internet</text></g>')

ZX, ZW = VX + 64, VW - 80
VMX, VMW, VMH = ZX + 76, ZW - 96, 92
ZONES = {1: (VY + 44, VM1, "10.90.1.4"), 2: (VY + 236, VM2, "10.90.1.5")}
VM_C = {}
for vm, (zy, hue, ip) in ZONES.items():
    add(f'<rect x="{ZX}" y="{zy}" width="{ZW}" height="176" rx="12" fill="{PANEL}" stroke="{hue}" stroke-width="1.3" stroke-dasharray="7 5"/>')
    add(f'<text class="t" x="{ZX + 14}" y="{zy + 22}" font-size="12.5" font-weight="800" style="fill:{hue}">Zone {vm}</text>')
    vy = zy + 40
    VM_C[vm] = vy + VMH / 2
    add(f'<rect x="{VMX}" y="{vy}" width="{VMW}" height="{VMH}" rx="12" fill="{PANEL}" stroke="{hue}" stroke-width="1.6" filter="url(#lift)"/>')
    add(f'<rect x="{VMX}" y="{vy}" width="8" height="{VMH}" rx="4" fill="{hue}"/>')
    add(f'<text class="t" x="{VMX + 22}" y="{vy + 28}" font-size="15" font-weight="800" style="fill:{hue}">vm-web-0{vm}</text>')
    add(f'<text class="t m" x="{VMX + 22}" y="{vy + 49}" font-size="10.5" style="fill:{MUTED}">{ip} &#183; no public IP</text>')
    # service status line
    sy = vy + 74
    if vm == 1:
        add(f'<g class="{win((0, T_STOP), (T_START, 0.985))}"><circle cx="{VMX + 28}" cy="{sy - 4}" r="5" fill="{GREEN}"/>'
            f'<text class="t m" x="{VMX + 40}" y="{sy}" font-size="11" font-weight="700" style="fill:{GREEN}">lab-web active</text></g>')
        add(f'<g class="{win((T_STOP, T_START))}"><circle cx="{VMX + 28}" cy="{sy - 4}" r="5" fill="{RED}"/>'
            f'<text class="t m" x="{VMX + 40}" y="{sy}" font-size="11" font-weight="700" style="fill:{RED}">lab-web stopped (VM still on)</text></g>')
    else:
        add(f'<circle cx="{VMX + 28}" cy="{sy - 4}" r="5" fill="{GREEN}"/>'
            f'<text class="t m" x="{VMX + 40}" y="{sy}" font-size="11" font-weight="700" style="fill:{GREEN}">lab-web active</text>')

# note under the VNet: what lets the probe in
add(f'<rect x="{VX}" y="{VY + VH + 14}" width="{VW}" height="76" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
add(f'<g class="{win((0, P6[0]))}"><text class="t" x="{VX + 18}" y="{VY + VH + 44}" font-size="12.5" font-weight="700">No VM has a public IP: the load balancer is the only way in.</text>'
    f'<text class="t" x="{VX + 18}" y="{VY + VH + 66}" font-size="11.5" style="fill:{MUTED}">The LB keeps the customer\'s IP, so the NSG must allow 80 from Internet.</text></g>')
add(f'<g class="{win((P6[0], 0.985))}"><text class="t" x="{VX + 18}" y="{VY + VH + 44}" font-size="12.5" font-weight="700" style="fill:{PROBE}">The probe comes from AzureLoadBalancer, not Internet:</text>'
    f'<text class="t" x="{VX + 18}" y="{VY + VH + 66}" font-size="11.5" style="fill:{MUTED}">default rule 65001 still lets it in, so it keeps reporting healthy.</text></g>')

# ---------------------------------------------------------------- movement helpers
PILL_H = 26


def pill(span, start, end, label, fill, w=104, travel=0.85):
    sx, sy = start
    ex, ey = end
    cls = mover(span, ex - sx, ey - sy, travel)
    add(f'<g class="{cls}"><rect x="{sx - w / 2}" y="{sy - PILL_H / 2}" width="{w}" height="{PILL_H}" rx="13" fill="{fill}" filter="url(#lift)"/>'
        f'<text class="t" x="{sx}" y="{sy + 4.5}" font-size="11.5" font-weight="800" text-anchor="middle" style="fill:#fff">{label}</text></g>')


def dash(span, d, hue):
    add(f'<g class="{win(span)}"><path d="{d}" fill="none" stroke="{hue}" stroke-width="2.2" stroke-dasharray="5 6" opacity="0.8"/></g>')


def glow(span, x, y, w, h, hue):
    add(f'<g class="{win(span)}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="11" fill="none" stroke="{hue}" stroke-width="2.6"/></g>')


def badge(span, x, y, text, ok, w=110):
    hue, soft = (GREEN, GREEN_D) if ok else (RED, RED_D)
    add(f'<g class="{win(span)}"><rect x="{x}" y="{y}" width="{w}" height="24" rx="8" fill="{soft}" stroke="{hue}" stroke-width="1.3"/>'
        f'<text class="t m" x="{x + w / 2}" y="{y + 16.5}" font-size="11" font-weight="800" text-anchor="middle" style="fill:{hue}">{text}</text></g>')


ENTRY_X = VMX - 44        # where a pill stops in front of a VM
NSG_STOP = NX - 44        # where a pill stops in front of the NSG


def send(span, f0, f1, target, ok, row, stamp, text):
    """One customer request: customer -> LB (hash) -> VM or blocked, then a terminal line."""
    a, m, b = at(span, f0), at(span, f0 + (f1 - f0) * 0.4), at(span, f1)
    pill((a, m), (CX + CW, REQ_Y), (LX + 4, RULE_Y + 32), "GET /", INK, w=84)
    glow((m, b), LX + 14, RULE_Y - 2, LW - 28, 68, LB)
    if target == "nsg":
        ty, ex = RULE_Y + 32, NSG_STOP
    else:
        ty, ex = VM_C[target], ENTRY_X
    hue = GREEN if ok else RED
    dash((m, b), f"M{LX + LW} {RULE_Y + 32} L{ex + 52} {ty}", hue)
    pill((m, b), (LX + LW + 4, RULE_Y + 32), (ex, ty), "GET /", LB, w=84)
    if not ok:
        mark_x = NX - 16 if target == "nsg" else VMX + 4
        add(f'<g class="{win((b, span[1]))}"><circle cx="{mark_x}" cy="{ty}" r="13" fill="{RED}"/>'
            f'<text class="t" x="{mark_x}" y="{ty + 5}" font-size="15" font-weight="800" text-anchor="middle" style="fill:#fff">&#10005;</text></g>')
    term_line(row, b, span[1], stamp, text, ok)


def probe(span, f0, f1, vm, ok, label=None):
    a, b = at(span, f0), at(span, f1)
    glow((a, b), LX + 14, PR_Y - 2, LW - 28, 76, PROBE)
    y = VM_C[vm]
    dash((a, b), f"M{LX + LW} {PR_Y + 36} L{ENTRY_X + 40} {y}", PROBE)
    pill((a, b), (LX + LW + 4, PR_Y + 36), (ENTRY_X, y), "probe /", PROBE, w=84)
    badge((b, span[1]), VMX + VMW - 118, y - 44 + (0 if vm == 1 else 0), label or ("200 OK" if ok else "no answer"), ok)


# 1 both healthy: a probe to each, then two requests hashed to different VMs
probe(P1, 0.02, 0.16, 1, True)
probe(P1, 0.02, 0.16, 2, True)
send(P1, 0.22, 0.55, 2, True, 0, "21:04:10", "hello from vm-web-02")
send(P1, 0.58, 0.92, 1, True, 1, "21:04:10", "hello from vm-web-01")

# 2 lab-web stops on vm-web-01; the LB has not noticed yet
add(f'<g class="{win((T_STOP, T_DOWN))}"><rect x="{VMX - 4}" y="{VM_C[1] - VMH / 2 - 4}" width="{VMW + 8}" height="{VMH + 8}" rx="14" fill="none" stroke="{RED}" stroke-width="2.4" class="anim" style="animation:pulse 1.2s ease-in-out infinite"/></g>')
send(P2, 0.20, 0.52, 2, True, 0, "21:04:26", "hello from vm-web-02")
send(P2, 0.56, 0.90, 1, False, 1, "21:04:27", "--- no reply ---")

# 3 the next probe fails; vm-web-01 leaves the pool; everyone goes to vm-web-02
probe(P3, 0.04, 0.28, 1, False)
send(P3, 0.36, 0.64, 2, True, 0, "21:04:32", "hello from vm-web-02")
send(P3, 0.66, 0.94, 2, True, 1, "21:04:33", "hello from vm-web-02")

# 4 lab-web back on, but the pool still says out: no traffic, no failures
add(f'<g class="{win((T_START, P5[0]))}"><text class="t" x="{VMX + VMW - 12}" y="{VM_C[1] + 30}" font-size="11" font-weight="700" text-anchor="end" style="fill:{AMBER}">waiting for a probe</text></g>')
send(P4, 0.24, 0.56, 2, True, 0, "21:10:20", "hello from vm-web-02")
send(P4, 0.60, 0.92, 2, True, 1, "21:10:22", "hello from vm-web-02")

# 5 the probe passes; vm-web-01 rejoins
probe(P5, 0.04, 0.28, 1, True)
send(P5, 0.36, 0.64, 1, True, 0, "21:10:25", "hello from vm-web-01")
send(P5, 0.66, 0.94, 2, True, 1, "21:10:25", "hello from vm-web-02")

# 6 the NSG trap: customers stopped at the NSG, the probe sails through
send(P6, 0.08, 0.38, "nsg", False, 0, "21:37:19", "--- no reply ---")
probe(P6, 0.42, 0.60, 1, True, "200 OK (100)")
probe(P6, 0.42, 0.60, 2, True, "200 OK (100)")
send(P6, 0.64, 0.94, "nsg", False, 1, "21:37:22", "--- no reply ---")

# ---------------------------------------------------------------- step tracker
STEPS = ["Both healthy", "Stop lab-web", "Probe pulls it", "Restart", "Probe adds it", "NSG trap"]
HUES = [GREEN, RED, AMBER, GREEN, GREEN, RED]
TL_Y, TL_H, TL_GAP = 712, 34, 8
seg_w = (W - 48 - TL_GAP * (N - 1)) / N
for i, (span, label, hue) in enumerate(zip(PH, STEPS, HUES)):
    x = 24 + i * (seg_w + TL_GAP)
    add(f'<rect x="{x}" y="{TL_Y}" width="{seg_w}" height="{TL_H}" rx="9" fill="{PANEL}" stroke="{EDGE}"/>')
    add(f'<text class="t" x="{x + 14}" y="{TL_Y + 22}" font-size="12" style="fill:{FAINT}"><tspan font-weight="800">{i + 1}</tspan>  {label}</text>')
    add(f'<g class="{win(span)}"><rect x="{x}" y="{TL_Y}" width="{seg_w}" height="{TL_H}" rx="9" fill="{hue}"/>'
        f'<text class="t" x="{x + 14}" y="{TL_Y + 22}" font-size="12" font-weight="700" style="fill:#fff"><tspan font-weight="800">{i + 1}</tspan>  {label}</text></g>')
    if i < N - 1:
        add(f'<g class="{win((span[1], 0.985))}"><text class="t" x="{x + seg_w - 22}" y="{TL_Y + 22}" font-size="13" font-weight="800" style="fill:{hue}">{"✕" if hue == RED else "✓"}</text></g>')
css.append(f"@keyframes prog{{0%{{transform:scaleX(0)}}98.5%{{transform:scaleX(1)}}100%{{transform:scaleX(1)}}}}"
           f".prog{{animation:prog {CYCLE}s linear infinite;transform-origin:24px 0px}}")
add(f'<rect x="24" y="{TL_Y + TL_H + 6}" width="{W - 48}" height="4" rx="2" fill="{EDGE}"/>')
add(f'<rect class="anim prog" x="24" y="{TL_Y + TL_H + 6}" width="{W - 48}" height="4" rx="2" fill="{LB}"/>')

# bottom caption bar
CAPS = [
    (P1, GREEN, "Not round robin:", "the LB hashes source IP and port, destination IP and port, and protocol. A new port can land anywhere."),
    (P2, RED, "Lost requests:", "the LB only learns at the next probe, so for a few seconds some customers hit a dead page."),
    (P3, AMBER, "Failover:", "worst case is about interval x threshold = 5 s x 1. The website itself never went down."),
    (P4, GREEN, "No half-ready VM:", "a recovering VM gets nothing until it proves itself, so the restart costs no requests."),
    (P5, GREEN, "Back in rotation:", "one passing probe (threshold 1) and new connections are hashed across both VMs again."),
    (P6, RED, "Healthy is not reachable:", "the probe uses its own path. Watch it, and also test from outside like a customer."),
]
add(f'<rect x="24" y="{H - 136}" width="{W - 48}" height="48" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, lead, rest in CAPS:
    add(f'<text class="{win(span)} t" x="44" y="{H - 106}" font-size="14"><tspan font-weight="800" style="fill:{hue}">{lead}</tspan> {rest}</text>')

add(f'<text class="t" x="{W / 2}" y="{H - 54}" font-size="13" text-anchor="middle">'
    f'<tspan font-weight="800" style="fill:{LB}">Failover is automatic, not instant.</tspan> '
    f'The health probe decides who gets new connections.</text>')
add(f'<text class="t" x="{W / 2}" y="{H - 30}" font-size="11.5" text-anchor="middle" style="fill:{MUTED}">'
    f'Times are the lab\'s real curl output. Dark pills = customer requests, blue pills = health probes.</text>')

defs = f'''<defs>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{GRID}"/></pattern>
<filter id="lift" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#5B4A2E" flood-opacity="0.12"/></filter>
</defs>'''

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="A customer sends requests to a Standard public load balancer with two web VMs in zones 1 and 2. '
       f'Both answer at first. When the web service stops on vm-web-01, requests hashed to it get no reply until the next health probe fails '
       f'about 4 seconds later, then all traffic goes to vm-web-02. When the service restarts, vm-web-01 gets no traffic until a probe passes, '
       f'then rejoins with no lost requests. Finally an NSG rule denies port 80 from the internet: customers time out while the probe, '
       f'which comes from the AzureLoadBalancer tag, still reports both VMs healthy.">'
       f'<title>Load balancer failover</title>'
       f'<style>{"".join(css)}</style>{defs}' + "".join(body) + '</svg>')
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg), "bytes")
