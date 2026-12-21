"""Builds 10-monitoring-alerts/diagrams/alert-timeline.svg: an animated view of lab 10.
Two web VMs behind lb-web, a metric alert on the health probe (a state), a log
alert on systemd's "Stopped lab-web" syslog line (an event), one action group,
and an inbox. Six phases, from the lab's real timings:
normal, lab-web stopped (the LB routes around it, nobody is told), both alerts
fire, the stateless rule's duplicates, the event ageing out (the log alert
resolves while the site is still down), and the restart.

Each phase has a short caption at the TOP that changes exactly when its
movement happens, a step tracker along the bottom, and 8 seconds a step.
Lab 10 has its own "ops console" colourway: cool mint paper, blue for metrics,
amber for logs, violet for notifications.

Usage: python lab10_alert_timeline.py <output.svg>
"""
import sys

OUT = sys.argv[1]

BG, GRID = "#EEF3F1", "#DCE5E1"
PANEL, EDGE, SOFT = "#FFFFFF", "#CBD6D1", "#F7FAF9"
INK, MUTED, FAINT = "#17212B", "#566370", "#9AA6B0"
MET = "#1D4ED8"          # metrics: blue
LOG = "#B45309"          # logs: amber
NOTE = "#6D28D9"         # action group and email: violet
GREEN, GREEN_D = "#15803D", "#DCFCE7"
RED, RED_D = "#DC2626", "#FEE2E2"
AMBER_D = "#FEF3C7"
FONT = "Segoe UI, -apple-system, Helvetica, Arial, sans-serif"
MONO = "Cascadia Mono, Consolas, Menlo, monospace"

W, H = 1200, 910
CYCLE = 48  # 8 seconds a step
N = 6
PH = [(round(i * 0.164, 3), round((i + 1) * 0.164, 3)) for i in range(N)]
PH[-1] = (PH[-1][0], 0.985)
P1, P2, P3, P4, P5, P6 = PH
END = 0.985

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
        frames += [(1.0, 1)] if off >= END else [(off, 1), (off + fade, 0)]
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

# masthead: a bell, for "alert"
add(f'<g transform="translate(50 50)"><circle r="25" fill="{NOTE}"/>'
    f'<path d="M-10 6 C-10 -2 -9 -12 0 -12 C9 -12 10 -2 10 6 L13 10 H-13 Z" fill="#fff"/>'
    f'<circle cx="0" cy="14" r="3.6" fill="#fff"/></g>')
add(f'<text class="t" x="92" y="42" font-size="24" font-weight="700">The website breaks: how long until someone is told, and when does it stop?</text>')
add(f'<text class="t" x="92" y="70" font-size="14" style="fill:{MUTED}">az-104-labs &#183; lab 10 monitoring and alerting &#183; a metric alert on the probe, a log alert on syslog, one action group</text>')
add(f'<rect x="24" y="90" width="{W - 48}" height="3" rx="1.5" fill="{NOTE}"/>')

TOPS = [
    (P1, GREEN, "1  Normal: the probe checks each VM every 5 s, and the agent ships syslog to the workspace"),
    (P2, RED, "2  lab-web stops on vm-web-01: the LB routes around it in seconds, but nobody is told"),
    (P3, NOTE, "3  About 3 minutes later both alerts fire, and the email lands the same minute"),
    (P4, RED, "4  Stateless log rule: one stop became four alerts, and none of them ever resolved"),
    (P5, RED, "5  Stateful, site left down: the log alert RESOLVES anyway once the line is 5 min old"),
    (P6, GREEN, "6  Restart: the probe passes in seconds; the metric alert resolves 6 min 31 s later"),
]
add(f'<rect x="24" y="106" width="{W - 48}" height="42" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, text in TOPS:
    add(f'<g class="{win(span)}"><rect x="24" y="106" width="7" height="42" rx="3" fill="{hue}"/>'
        f'<text class="t" x="{W / 2}" y="133" font-size="16" font-weight="700" text-anchor="middle" style="fill:{hue}">{text}</text></g>')

# key moments
T_STOP = at(P2, 0.10)
T_OUT = at(P2, 0.40)        # probe fails, LB pulls vm-web-01
T_LINE = at(P2, 0.85)       # "Stopped" line lands in the workspace (+1:45)
T_LOGF = at(P3, 0.30)       # log alert fires (+2:45)
T_METF = at(P3, 0.60)       # metric alert fires (+3:16)
T_LOGR = at(P5, 0.55)       # log alert resolves (+15:42), site still down
T_START = at(P6, 0.08)
T_IN = at(P6, 0.30)         # probe passes, back in the pool
T_METR = at(P6, 0.75)       # metric alert resolves (+6:31 after restart)
DOWN = (T_STOP, T_START)


def panel(x, y, w, h, title, hue, sub=None):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PANEL}" stroke="{hue}" stroke-width="1.5" filter="url(#lift)"/>')
    add(f'<rect x="{x}" y="{y}" width="{w}" height="6" rx="3" fill="{hue}"/>')
    add(f'<text class="t" x="{x + 16}" y="{y + 30}" font-size="14.5" font-weight="800" style="fill:{hue}">{title}</text>')
    if sub:
        add(f'<text class="t" x="{x + 16}" y="{y + 49}" font-size="11" style="fill:{MUTED}">{sub}</text>')


def state(span, x, y, text, hue, soft, w=150):
    add(f'<g class="{win(*span) if isinstance(span, list) else win(span)}"><rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="{soft}" stroke="{hue}" stroke-width="1.3"/>'
        f'<text class="t" x="{x + w / 2}" y="{y + 17.5}" font-size="12" font-weight="800" text-anchor="middle" style="fill:{hue}">{text}</text></g>')


PILL_H = 24


def pill(span, start, end, label, fill, w=96, travel=0.85):
    sx, sy = start
    ex, ey = end
    add(f'<g class="{mover(span, ex - sx, ey - sy, travel)}"><rect x="{sx - w / 2}" y="{sy - PILL_H / 2}" width="{w}" height="{PILL_H}" rx="12" fill="{fill}" filter="url(#lift)"/>'
        f'<text class="t" x="{sx}" y="{sy + 4.5}" font-size="11" font-weight="800" text-anchor="middle" style="fill:#fff">{label}</text></g>')


# ---------------------------------------------------------------- column 1: LB and VMs
C1X, C1W = 24, 270
panel(C1X, 166, C1W, 128, "lb-web", MET, "probe HTTP / every 5 s")
POOL = {1: 240, 2: 274}
for vm in (1, 2):
    y = POOL[vm]
    add(f'<text class="t" x="{C1X + 18}" y="{y + 4}" font-size="12.5" font-weight="700">vm-web-0{vm}</text>')
spans_in1 = [(0, T_OUT), (T_IN, END)]
state(spans_in1, C1X + 112, POOL[1] - 13, "in the pool", GREEN, GREEN_D, w=140)
state((T_OUT, T_IN), C1X + 112, POOL[1] - 13, "out: probe failed", RED, RED_D, w=140)
state((0, END), C1X + 112, POOL[2] - 13, "in the pool", GREEN, GREEN_D, w=140)

VMY = {1: 310, 2: 470}
for vm in (1, 2):
    y = VMY[vm]
    panel(C1X, y, C1W, 146, f"vm-web-0{vm}", INK, f"10.100.1.{3 + vm} &#183; zone {vm} &#183; no public IP")
    add(f'<text class="t" x="{C1X + 18}" y="{y + 78}" font-size="12" style="fill:{MUTED}">VM status</text>')
    state((0, END), C1X + 112, y + 60, "Running", GREEN, GREEN_D, w=140)
    add(f'<text class="t" x="{C1X + 18}" y="{y + 112}" font-size="12" style="fill:{MUTED}">lab-web</text>')
    if vm == 1:
        state([(0, T_STOP), (T_START, END)], C1X + 112, y + 94, "active", GREEN, GREEN_D, w=140)
        state(DOWN, C1X + 112, y + 94, "stopped", RED, RED_D, w=140)
        add(f'<g class="{win(DOWN)}"><rect x="{C1X - 3}" y="{y - 3}" width="{C1W + 6}" height="152" rx="16" fill="none" stroke="{RED}" stroke-width="2.4" class="anim" style="animation:pulse 1.2s ease-in-out infinite"/></g>')
    else:
        state((0, END), C1X + 112, y + 94, "active", GREEN, GREEN_D, w=140)
    add(f'<text class="t m" x="{C1X + 18}" y="{y + 138}" font-size="10" style="fill:{FAINT}">agent: AzureMonitorLinuxAgent</text>')

# clock
add(f'<rect x="{C1X}" y="632" width="{C1W}" height="64" rx="14" fill="{INK}"/>')
add(f'<text class="t" x="{C1X + 16}" y="655" font-size="11" style="fill:{FAINT}">since lab-web stopped</text>')
CLOCK = [
    ((0, T_STOP), "no outage", GREEN),
    ((T_STOP, T_LINE), "+0:00 &#8230; LB pulls it in seconds", "#FCA5A5"),
    ((T_LINE, T_LOGF), "+1:45  log line lands", "#FCD34D"),
    ((T_LOGF, P4[0]), "+2:45 log &#183; +3:16 metric", "#C4B5FD"),
    ((P4[0], P5[0]), "+3:20  then 3 more alerts", "#FCA5A5"),
    ((P5[0], T_LOGR), "+2:45  log alert fired", "#C4B5FD"),
    ((T_LOGR, P6[0]), "+15:42  &quot;resolved&quot;, still down", "#FCA5A5"),
    ((P6[0], END), "restart &#8594; +6:31 resolved", "#86EFAC"),
]
for span, text, hue in CLOCK:
    add(f'<text class="{win(span)} t m" x="{C1X + 16}" y="683" font-size="13.5" font-weight="800" style="fill:{hue}">{text}</text>')

# ---------------------------------------------------------------- column 2: metric store and workspace
C2X, C2W = 324, 290
panel(C2X, 166, C2W, 150, "Platform metric", MET, "Health Probe Status &#183; 10.100.1.4")
for span, val, hue in [([(0, T_OUT), (T_IN, END)], "100", GREEN), ((T_OUT, T_IN), "0", RED)]:
    add(f'<text class="{win(*span) if isinstance(span, list) else win(span)} t" x="{C2X + C2W / 2}" y="282" font-size="46" font-weight="800" text-anchor="middle" style="fill:{hue}">{val}</text>')
add(f'<text class="t" x="{C2X + C2W / 2}" y="304" font-size="11" text-anchor="middle" style="fill:{MUTED}">a state: what the probe sees right now</text>')

WSY = 336
panel(C2X, WSY, C2W, 360, "law-lab-monitor", LOG, "Syslog, daemon at Info and above")
ROWS = [WSY + 82 + k * 34 for k in range(8)]


def row(k, span, proc, msg, hue=MUTED, hl=None):
    y = ROWS[k]
    g = f'<g class="{win(*span) if isinstance(span, list) else win(span)}">'
    if hl:
        g += f'<rect x="{C2X + 10}" y="{y - 18}" width="{C2W - 20}" height="28" rx="7" fill="{hl}"/>'
    g += (f'<text class="t m" x="{C2X + 18}" y="{y}" font-size="10.5" font-weight="700" style="fill:{hue}">{proc}</text>'
          f'<text class="t m" x="{C2X + 136}" y="{y}" font-size="10.5" style="fill:{hue}">{msg}</text></g>')
    add(g)


NOISE = [("MetricsExtension", "HeartbeatSignal"), ("python3", "GET / 200"), ("python3", "GET / 200"),
         ("MetricsExtension", "HeartbeatSignal"), ("python3", "GET / 200")]
for k, (p, msg) in enumerate(NOISE):
    row(k, (0, END), p, msg, FAINT)
row(5, (T_LINE, T_LOGR), "systemd", "Stopped lab-web", LOG, AMBER_D)
row(5, (T_LOGR, P6[0]), "systemd", "Stopped lab-web (old)", FAINT)
row(6, (T_START, END), "systemd", "Started lab-web", GREEN, GREEN_D)
add(f'<text class="t" x="{C2X + 16}" y="{WSY + 340}" font-size="11" style="fill:{MUTED}">~90% of rows are monitoring traffic</text>')
add(f'<g class="{win((T_LOGR, P6[0]))}"><text class="t" x="{C2X + 16}" y="{WSY + 316}" font-size="11.5" font-weight="800" style="fill:{RED}">the 5-minute window is now empty</text></g>')

# ---------------------------------------------------------------- column 3: the two alert rules
C3X, C3W = 644, 262
panel(C3X, 166, C3W, 150, "alert-lb-probe-down", MET, "metric &#183; probe &lt; 100 &#183; Sev 1")
state([(0, T_METF), (T_METR, END)], C3X + 16, 260, "OK" if True else "", GREEN, GREEN_D, w=230)
state((T_METF, T_METR), C3X + 16, 260, "FIRED", RED, RED_D, w=230)
add(f'<g class="{win((T_METR, END))}"><text class="t" x="{C3X + 16}" y="304" font-size="11" font-weight="700" style="fill:{GREEN}">resolved after 3 good minutes</text></g>')
add(f'<g class="{win((T_LOGR, P6[0]))}"><text class="t" x="{C3X + 16}" y="304" font-size="11" font-weight="700" style="fill:{RED}">still fired: the site is still down</text></g>')

panel(C3X, WSY, C3W, 360, "alert-lab-web-stopped", LOG, "log &#183; KQL every 1 min over 5 min &#183; Sev 2")
add(f'<text class="t m" x="{C3X + 16}" y="{WSY + 76}" font-size="10" style="fill:{MUTED}">Syslog | where ProcessName == "systemd"</text>')
add(f'<text class="t m" x="{C3X + 16}" y="{WSY + 91}" font-size="10" style="fill:{MUTED}">  and SyslogMessage has "Stopped lab-web"</text>')
state([(0, T_LOGF), (P6[0], END)], C3X + 16, WSY + 108, "OK", GREEN, GREEN_D, w=230)
state([(T_LOGF, P4[0]), (P5[0], T_LOGR)], C3X + 16, WSY + 108, "FIRED", RED, RED_D, w=230)
state((P4[0], P5[0]), C3X + 16, WSY + 108, "FIRED x4 (stateless)", RED, RED_D, w=230)
state((T_LOGR, P6[0]), C3X + 16, WSY + 108, "RESOLVED (site still down)", LOG, AMBER_D, w=230)
# stateless instances
for k, t in enumerate(["03:24:32", "03:24:58", "03:26:23", "03:26:53"]):
    y = WSY + 160 + k * 30
    add(f'<g class="{win((at(P4, 0.08 + k * 0.18), P5[0]))}"><rect x="{C3X + 16}" y="{y}" width="230" height="24" rx="7" fill="{RED_D}"/>'
        f'<text class="t m" x="{C3X + 28}" y="{y + 16}" font-size="10.5" font-weight="700" style="fill:{RED}">alert #{k + 1}  fired {t}  open</text></g>')
add(f'<g class="{win((at(P4, 0.8), P5[0]))}"><text class="t" x="{C3X + 16}" y="{WSY + 300}" font-size="11.5" font-weight="700" style="fill:{RED}">same line, re-read on every run</text></g>')
add(f'<g class="{win((P5[0], T_LOGR))}"><text class="t" x="{C3X + 16}" y="{WSY + 180}" font-size="12" style="fill:{MUTED}">auto-resolve on: one alert</text>'
    f'<text class="t" x="{C3X + 16}" y="{WSY + 200}" font-size="12" style="fill:{MUTED}">per problem, cleared when</text>'
    f'<text class="t" x="{C3X + 16}" y="{WSY + 220}" font-size="12" style="fill:{MUTED}">the query finds nothing</text></g>')
add(f'<g class="{win((T_LOGR, P6[0]))}"><text class="t" x="{C3X + 16}" y="{WSY + 180}" font-size="12.5" font-weight="800" style="fill:{RED}">An event alert says it</text>'
    f'<text class="t" x="{C3X + 16}" y="{WSY + 200}" font-size="12.5" font-weight="800" style="fill:{RED}">happened, not that it is</text>'
    f'<text class="t" x="{C3X + 16}" y="{WSY + 220}" font-size="12.5" font-weight="800" style="fill:{RED}">still happening.</text></g>')

# ---------------------------------------------------------------- column 4: action group and inbox
C4X, C4W = 936, 240
panel(C4X, 166, C4W, 96, "ag-lab-oncall", NOTE, "action group &#183; email")
add(f'<text class="t" x="{C4X + 16}" y="248" font-size="11" style="fill:{MUTED}">mail lands the minute it fires</text>')
panel(C4X, 282, C4W, 414, "Inbox", NOTE)
MAIL_Y = [282 + 52 + k * 44 for k in range(8)]


def mail(k, span, subj, when, hue):
    y = MAIL_Y[k]
    add(f'<g class="{win(*span) if isinstance(span, list) else win(span)}"><rect x="{C4X + 12}" y="{y}" width="{C4W - 24}" height="38" rx="8" fill="{SOFT}" stroke="{hue}" stroke-width="1.2"/>'
        f'<text class="t" x="{C4X + 22}" y="{y + 16}" font-size="11" font-weight="800" style="fill:{hue}">{subj}</text>'
        f'<text class="t m" x="{C4X + 22}" y="{y + 31}" font-size="10" style="fill:{MUTED}">{when}</text></g>')


add(f'<g class="{win((0, T_LOGF))}"><text class="t" x="{C4X + 16}" y="360" font-size="12" style="fill:{FAINT}">nothing yet</text></g>')
mail(0, (T_LOGF, P4[0]), "Fired:Sev2 lab-web-stopped", "+2:45 &#183; vm-web-01", RED)
mail(1, (T_METF, P4[0]), "Fired:Sev1 lb-probe-down", "+3:16 &#183; 10.100.1.4", RED)
mail(0, (P4[0], P5[0]), "Fired:Sev1 lb-probe-down", "+3:20", RED)
for k in range(4):
    mail(k + 1, (at(P4, 0.08 + k * 0.18), P5[0]), "Fired:Sev2 lab-web-stopped", f"duplicate {k + 1} of 4" if k else "+3:21", RED)
mail(0, (P5[0], END), "Fired:Sev2 lab-web-stopped", "+2:45", RED)
mail(1, (P5[0], END), "Fired:Sev1 lb-probe-down", "+3:16", RED)
mail(2, (T_LOGR, END), "Resolved:Sev2 lab-web-stopped", "+15:42 &#183; site STILL down", LOG)
mail(3, (T_METR, END), "Resolved:Sev1 lb-probe-down", "+6:31 after the restart", GREEN)

# ---------------------------------------------------------------- movement
LB_R = (C1X + C1W, 220)
VMC = {1: (C1X + C1W - 30, VMY[1] + 40), 2: (C1X + C1W - 30, VMY[2] + 40)}


def probe(span, f0, f1, vm, ok):
    a, b = at(span, f0), at(span, f1)
    pill((a, b), (C1X + 200, 284), (C1X + 200, VMY[vm] + 30), "probe /", MET if ok else RED, w=78)


def syslog(span, f0, f1, vm, label, hue=FAINT, w=110):
    a, b = at(span, f0), at(span, f1)
    pill((a, b), (C1X + C1W - 20, VMY[vm] + 120), (C2X + 70, WSY + 70), label, hue, w=w)


def notify(span, f0, f1, src_y, hue):
    a, m, b = at(span, f0), at(span, (f0 + f1) / 2), at(span, f1)
    pill((a, m), (C3X + C3W - 40, src_y), (C4X + 30, 214), "alert", hue, w=64)
    pill((m, b), (C4X + C4W / 2, 262), (C4X + C4W / 2, 330), "email", NOTE, w=64)


# 1 normal
probe(P1, 0.04, 0.28, 1, True)
probe(P1, 0.30, 0.54, 2, True)
syslog(P1, 0.10, 0.45, 1, "GET / 200")
syslog(P1, 0.55, 0.90, 2, "heartbeat")
# 2 stop: probe fails, the line ships
probe(P2, 0.18, 0.38, 1, False)
syslog(P2, 0.50, 0.85, 1, "Stopped lab-web", LOG, w=130)
# 3 both fire
pill((at(P3, 0.05), at(P3, 0.28)), (C2X + C2W - 10, WSY + 260), (C3X + 30, WSY + 120), "query: 1 row", LOG, w=100)
notify(P3, 0.30, 0.55, WSY + 120, LOG)
pill((at(P3, 0.40), at(P3, 0.58)), (C2X + C2W - 10, 250), (C3X + 30, 272), "0 &lt; 100", MET, w=80)
notify(P3, 0.60, 0.88, 272, MET)
# 4 stateless repeats
for k in range(4):
    notify(P4, 0.04 + k * 0.18, 0.16 + k * 0.18, WSY + 120, LOG)
# 5 the line ages out
pill((at(P5, 0.30), at(P5, 0.52)), (C2X + C2W - 10, WSY + 260), (C3X + 30, WSY + 120), "query: 0 rows", FAINT, w=100)
notify(P5, 0.56, 0.84, WSY + 120, LOG)
# 6 restart
syslog(P6, 0.02, 0.20, 1, "Started lab-web", GREEN, w=130)
probe(P6, 0.12, 0.30, 1, True)
notify(P6, 0.76, 0.96, 272, GREEN)

# ---------------------------------------------------------------- step tracker
STEPS = ["Normal", "Stop lab-web", "Both fire", "Stateless x4", "Event ages out", "Restart"]
HUES = [GREEN, RED, NOTE, RED, RED, GREEN]
TL_Y, TL_H, TL_GAP = 712, 34, 8
seg_w = (W - 48 - TL_GAP * (N - 1)) / N
for i, (span, label, hue) in enumerate(zip(PH, STEPS, HUES)):
    x = 24 + i * (seg_w + TL_GAP)
    add(f'<rect x="{x}" y="{TL_Y}" width="{seg_w}" height="{TL_H}" rx="9" fill="{PANEL}" stroke="{EDGE}"/>')
    add(f'<text class="t" x="{x + 14}" y="{TL_Y + 22}" font-size="12" style="fill:{FAINT}"><tspan font-weight="800">{i + 1}</tspan>  {label}</text>')
    add(f'<g class="{win(span)}"><rect x="{x}" y="{TL_Y}" width="{seg_w}" height="{TL_H}" rx="9" fill="{hue}"/>'
        f'<text class="t" x="{x + 14}" y="{TL_Y + 22}" font-size="12" font-weight="700" style="fill:#fff"><tspan font-weight="800">{i + 1}</tspan>  {label}</text></g>')
    if i < N - 1:
        add(f'<g class="{win((span[1], END))}"><text class="t" x="{x + seg_w - 22}" y="{TL_Y + 22}" font-size="13" font-weight="800" style="fill:{hue}">{"✕" if hue == RED else "✓"}</text></g>')
css.append(f"@keyframes prog{{0%{{transform:scaleX(0)}}98.5%{{transform:scaleX(1)}}100%{{transform:scaleX(1)}}}}"
           f".prog{{animation:prog {CYCLE}s linear infinite;transform-origin:24px 0px}}")
add(f'<rect x="24" y="{TL_Y + TL_H + 6}" width="{W - 48}" height="4" rx="2" fill="{EDGE}"/>')
add(f'<rect class="anim prog" x="24" y="{TL_Y + TL_H + 6}" width="{W - 48}" height="4" rx="2" fill="{NOTE}"/>')

CAPS = [
    (P1, GREEN, "Two signals:", "the probe result is a free platform metric; syslog costs per GB and is mostly monitoring noise."),
    (P2, RED, "The VM still says Running:", "only a check on the service itself can see this. The site stays up on vm-web-02."),
    (P3, NOTE, "Detection is the slow part:", "the minute must close, the data must land, the rule must run. The email is instant."),
    (P4, RED, "Auto-resolve was off:", "a 5-minute window, checked every minute, found the same line again and again."),
    (P5, RED, "Event, not state:", "the log alert watched one line. Once it aged out, Azure called the problem over."),
    (P6, GREEN, "Fire on one bad point, resolve on three good ones,", "so a flapping service does not flood the inbox."),
]
add(f'<rect x="24" y="{H - 136}" width="{W - 48}" height="48" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, lead, rest in CAPS:
    add(f'<text class="{win(span)} t" x="44" y="{H - 106}" font-size="14"><tspan font-weight="800" style="fill:{hue}">{lead}</tspan> {rest}</text>')

add(f'<text class="t" x="{W / 2}" y="{H - 54}" font-size="13" text-anchor="middle">'
    f'<tspan font-weight="800" style="fill:{NOTE}">The load balancer heals in seconds; people hear in minutes.</tspan> '
    f'For outages, alert on a state.</text>')
add(f'<text class="t" x="{W / 2}" y="{H - 30}" font-size="11.5" text-anchor="middle" style="fill:{MUTED}">'
    f'Times are the lab\'s real alert and log timestamps (20-21 Dec 2026). Blue = metric, amber = logs, violet = notifications.</text>')

defs = f'''<defs>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{GRID}"/></pattern>
<filter id="lift" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#1F3A33" flood-opacity="0.12"/></filter>
</defs>'''

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="Two web VMs behind a load balancer, a metric alert on the health probe and a log alert on syslog, both emailing through one action group. '
       f'When lab-web stops on vm-web-01 the VM still shows Running and the load balancer routes around it in seconds, but nobody is told. '
       f'The log line reaches the workspace after 1 minute 45 seconds; the log alert fires at 2 minutes 45 and the metric alert at 3 minutes 16, with emails the same minute. '
       f'With auto-resolve off, one stop produced four log alerts that never resolved. With it on and the site left down, the log alert resolved after 15 minutes 42 seconds '
       f'because its single Stopped line had aged out of the 5-minute window, while the metric alert stayed fired. After a restart the probe passes in seconds and the metric alert resolves 6 minutes 31 seconds later.">'
       f'<title>Alert timeline</title>'
       f'<style>{"".join(css)}</style>{defs}' + "".join(body) + '</svg>')
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg), "bytes")
