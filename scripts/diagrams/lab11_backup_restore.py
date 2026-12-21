"""Builds 11-backup-restore/diagrams/backup-restore.svg: an animated view of lab 11.
One VM holding a ledger file, a Recovery Services vault with an Enhanced
policy, the snapshot tier beside the disk, and a staging account. Six phases,
from the lab's real timings: protected but not backed up, the snapshot,
the copy into the vault, a deleted file restored, the whole VM restored as a
new one, and the teardown into soft delete.

Each phase has a short caption at the TOP that changes exactly when its
movement happens, a step tracker along the bottom, and 8 seconds a step.
Lab 11 has its own "vault" colourway: warm paper, teal for the snapshot tier,
indigo for the vault, green for restores, red for loss and deletion.

Usage: python lab11_backup_restore.py <output.svg>
"""
import sys

OUT = sys.argv[1]

BG, GRID = "#F4F0E8", "#E4DCCD"
PANEL, EDGE, SOFT = "#FFFFFF", "#D9D0C1", "#FAF8F4"
INK, MUTED, FAINT = "#1C1917", "#57534E", "#A8A29E"
SNAP, SNAP_D = "#0F766E", "#CCFBF1"     # snapshot tier: teal
VAULT, VAULT_D = "#3730A3", "#E0E7FF"   # vault: indigo
GREEN, GREEN_D = "#15803D", "#DCFCE7"
RED, RED_D = "#B91C1C", "#FEE2E2"
AMBER, AMBER_D = "#B45309", "#FEF3C7"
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
.bar{{transform-box:fill-box;transform-origin:0 50%}}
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


def W_(span):
    return win(*span) if isinstance(span, list) else win(span)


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


def grow(a, b, until):
    """A progress bar: fills from a to b, stays full until `until`."""
    _n[0] += 1
    name = f"g{_n[0]}"
    kf = (f"0%{{opacity:0;transform:scaleX(0)}}{pct(max(a - 0.001, 0))}{{opacity:0;transform:scaleX(0)}}"
          f"{pct(a + 0.002)}{{opacity:1;transform:scaleX(0.01)}}{pct(b)}{{opacity:1;transform:scaleX(1)}}"
          f"{pct(until)}{{opacity:1;transform:scaleX(1)}}{pct(min(until + 0.004, 1))}{{opacity:0;transform:scaleX(1)}}"
          f"100%{{opacity:0;transform:scaleX(1)}}")
    css.append(f"@keyframes {name}{{{kf}}}.{name}{{animation:{name} {CYCLE}s linear infinite}}")
    return f"anim bar {name}"


def at(span, frac):
    a, b = span
    return a + (b - a) * frac


body = []
add = body.append

add(f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>')
add(f'<rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>')

# masthead: a vault door
add(f'<g transform="translate(50 50)"><circle r="25" fill="{VAULT}"/>'
    f'<circle r="13" fill="none" stroke="#fff" stroke-width="3"/><circle r="3.5" fill="#fff"/>'
    f'<path d="M0 -13 V-7 M0 7 V13 M-13 0 H-7 M7 0 H13" stroke="#fff" stroke-width="3"/></g>')
add(f'<text class="t" x="92" y="42" font-size="24" font-weight="700">A backup is only real once restored: one file, then the whole VM</text>')
add(f'<text class="t" x="92" y="70" font-size="14" style="fill:{MUTED}">az-104-labs &#183; lab 11 backup and restore &#183; Recovery Services vault, Enhanced policy, Trusted Launch VM</text>')
add(f'<rect x="24" y="90" width="{W - 48}" height="3" rx="1.5" fill="{VAULT}"/>')

TOPS = [
    (P1, VAULT, "1  Protected, not yet backed up: enabling backup only enrols the VM"),
    (P2, SNAP, "2  Backup now: the disk is snapshotted beside the VM in 8 min, usable at once"),
    (P3, VAULT, "3  The snapshot is copied into the vault (18 min) and validated: 27 min in all"),
    (P4, GREEN, "4  payments.csv deleted: the recovery point is mounted, the file copied back, checksum OK"),
    (P5, GREEN, "5  Restore VM, create new: built from the snapshot in 2 min 14 s"),
    (P6, RED, "6  Teardown: backup data and then the vault go into soft delete for 14 days"),
]
add(f'<rect x="24" y="106" width="{W - 48}" height="42" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, text in TOPS:
    add(f'<g class="{win(span)}"><rect x="24" y="106" width="7" height="42" rx="3" fill="{hue}"/>'
        f'<text class="t" x="{W / 2}" y="133" font-size="16" font-weight="700" text-anchor="middle" style="fill:{hue}">{text}</text></g>')

# key moments
T_BK = at(P2, 0.10)      # Backup now
T_SNAP = at(P2, 0.80)    # snapshot done (+8:10)
T_XF0 = at(P3, 0.05)
T_XF1 = at(P3, 0.72)     # transfer done (+26)
T_VAL = at(P3, 0.88)     # validated (+27:17)
T_DEL = at(P4, 0.10)     # file deleted
T_MNT = at(P4, 0.38)     # recovery point mounted
T_CP = at(P4, 0.62)      # copied back, checksum OK
T_UM = at(P4, 0.86)      # unmounted
T_RV0 = at(P5, 0.10)
T_RV1 = at(P5, 0.55)     # restored VM created (2 min 14 s)
T_CHK = at(P5, 0.78)
T_STOP = at(P6, 0.12)    # delete backup data
T_VMD = at(P6, 0.42)     # VMs deleted
T_RG = at(P6, 0.70)      # resource group deleted, vault soft-deleted


def panel(x, y, w, h, title, hue, sub=None):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PANEL}" stroke="{hue}" stroke-width="1.5" filter="url(#lift)"/>')
    add(f'<rect x="{x}" y="{y}" width="{w}" height="6" rx="3" fill="{hue}"/>')
    add(f'<text class="t" x="{x + 16}" y="{y + 30}" font-size="14.5" font-weight="800" style="fill:{hue}">{title}</text>')
    if sub:
        add(f'<text class="t" x="{x + 16}" y="{y + 49}" font-size="11" style="fill:{MUTED}">{sub}</text>')


def state(span, x, y, text, hue, soft, w=150):
    add(f'<g class="{W_(span)}"><rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="{soft}" stroke="{hue}" stroke-width="1.3"/>'
        f'<text class="t" x="{x + w / 2}" y="{y + 17.5}" font-size="12" font-weight="800" text-anchor="middle" style="fill:{hue}">{text}</text></g>')


def label(span, x, y, text, hue=MUTED, size=11.5, weight=700, mono=False):
    add(f'<g class="{W_(span)}"><text class="t{" m" if mono else ""}" x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" style="fill:{hue}">{text}</text></g>')


PILL_H = 24


def pill(span, start, end, text, fill, w=96, travel=0.85):
    sx, sy = start
    ex, ey = end
    add(f'<g class="{mover(span, ex - sx, ey - sy, travel)}"><rect x="{sx - w / 2}" y="{sy - PILL_H / 2}" width="{w}" height="{PILL_H}" rx="12" fill="{fill}" filter="url(#lift)"/>'
        f'<text class="t" x="{sx}" y="{sy + 4.5}" font-size="11" font-weight="800" text-anchor="middle" style="fill:#fff">{text}</text></g>')


def progress(x, y, w, a, b, until, hue, soft):
    add(f'<g class="{win((a, until))}"><rect x="{x}" y="{y}" width="{w}" height="10" rx="5" fill="{soft}"/></g>')
    add(f'<rect class="{grow(a, b, until)}" x="{x}" y="{y}" width="{w}" height="10" rx="5" fill="{hue}"/>')


# ---------------------------------------------------------------- column 1: the VMs
C1X, C1W = 24, 280
VM1Y = 166
panel(C1X, VM1Y, C1W, 230, "vm-ledger-01", INK, "10.110.1.4 &#183; zone 1 &#183; Trusted Launch")
LBX = C1X + 18
SX = C1X + 124
label((0, T_VMD), LBX, VM1Y + 86, "VM", MUTED, 12, 400)
state([(0, T_VMD)], SX, VM1Y + 68, "Running", GREEN, GREEN_D, w=140)
label((T_VMD, END), LBX, VM1Y + 96, "VM deleted: its disk and NIC", MUTED, 12.5, 700)
label((T_VMD, END), LBX, VM1Y + 118, "went with it (deleteOption: Delete)", MUTED, 12.5, 700)
label((0, T_VMD), LBX, VM1Y + 120, "payments.csv", MUTED, 12, 400)
state((0, T_DEL), SX, VM1Y + 102, "present &#183; 242 B", GREEN, GREEN_D, w=140)
state((T_DEL, T_CP), SX, VM1Y + 102, "DELETED", RED, RED_D, w=140)
state((T_CP, T_VMD), SX, VM1Y + 102, "restored", GREEN, GREEN_D, w=140)
label((0, T_VMD), LBX, VM1Y + 154, "sha256sum -c", MUTED, 12, 400)
state([(0, T_DEL), (T_CP, T_VMD)], SX, VM1Y + 136, "OK", GREEN, GREEN_D, w=140)
state((T_DEL, T_CP), SX, VM1Y + 136, "no such file", RED, RED_D, w=140)
label((0, T_VMD), LBX, VM1Y + 188, "backup disk", MUTED, 12, 400)
state([(0, T_MNT), (T_UM, T_VMD)], SX, VM1Y + 170, "none", FAINT, SOFT, w=140)
state((T_MNT, T_UM), SX, VM1Y + 170, "/dev/sdb mounted", SNAP, SNAP_D, w=140)
add(f'<text class="t m" x="{LBX}" y="{VM1Y + 218}" font-size="10" style="fill:{FAINT}">/srv/ledger &#183; fictional payments</text>')
add(f'<g class="{win((T_DEL, T_CP))}"><rect x="{C1X - 3}" y="{VM1Y - 3}" width="{C1W + 6}" height="236" rx="16" fill="none" stroke="{RED}" stroke-width="2.4" class="anim" style="animation:pulse 1.2s ease-in-out infinite"/></g>')

VM2Y = 414
add(f'<g class="{win((0, T_RV1))}"><rect x="{C1X}" y="{VM2Y}" width="{C1W}" height="200" rx="14" fill="none" stroke="{FAINT}" stroke-width="1.4" stroke-dasharray="6 5"/>'
    f'<text class="t" x="{C1X + C1W / 2}" y="{VM2Y + 104}" font-size="12" text-anchor="middle" style="fill:{FAINT}">no second VM yet</text></g>')
add(f'<g class="{win((T_RV1, END))}">')
panel(C1X, VM2Y, C1W, 200, "vm-ledger-restored", GREEN, "10.110.1.5 &#183; zone 1 &#183; built by Azure Backup")
add('</g>')
add(f'<g class="{win((T_RV1, T_VMD))}">')
add(f'<text class="t" x="{LBX}" y="{VM2Y + 86}" font-size="12" style="fill:{MUTED}">public IP</text>')
add(f'<text class="t" x="{LBX}" y="{VM2Y + 120}" font-size="12" style="fill:{MUTED}">hostname</text>')
add(f'<text class="t" x="{LBX}" y="{VM2Y + 154}" font-size="12" style="fill:{MUTED}">sha256sum -c</text>')
add('</g>')
state((T_RV1, T_VMD), SX, VM2Y + 68, "none", AMBER, AMBER_D, w=140)
state((T_RV1, T_VMD), SX, VM2Y + 102, "vm-ledger-01", AMBER, AMBER_D, w=140)
state((T_CHK, T_VMD), SX, VM2Y + 136, "OK", GREEN, GREEN_D, w=140)
label((T_VMD, END), LBX, VM2Y + 96, "VM deleted, but its disk and NIC", RED, 12.5, 800)
label((T_VMD, END), LBX, VM2Y + 118, "stayed behind (Detach), still billing", RED, 12.5, 800)
label((T_RV1, T_VMD), LBX, VM2Y + 186, "a copy of the disk, not of the VM's Azure identity", MUTED, 10, 600)

# clock
add(f'<rect x="{C1X}" y="632" width="{C1W}" height="64" rx="14" fill="{INK}"/>')
add(f'<text class="t" x="{C1X + 16}" y="655" font-size="11" style="fill:{FAINT}">elapsed</text>')
CLOCK = [
    ((0, T_BK), "no recovery points", "#D6D3D1"),
    ((T_BK, T_SNAP), "+0:00  snapshot running", "#5EEAD4"),
    ((T_SNAP, P3[0]), "+8:10  restorable", "#5EEAD4"),
    ((P3[0], T_VAL), "+8:10  copying to vault", "#A5B4FC"),
    ((T_VAL, P4[0]), "+27:17  job completed", "#A5B4FC"),
    ((P4[0], P5[0]), "file back in minutes", "#86EFAC"),
    ((P5[0], P6[0]), "VM back in 2:14", "#86EFAC"),
    ((P6[0], END), "purge 4 Jan 2027", "#FCA5A5"),
]
for span, text, hue in CLOCK:
    add(f'<text class="{win(span)} t m" x="{C1X + 16}" y="683" font-size="13.5" font-weight="800" style="fill:{hue}">{text}</text>')

# ---------------------------------------------------------------- column 2: snapshot tier and staging
C2X, C2W = 334, 290
SNY = 166
panel(C2X, SNY, C2W, 300, "Snapshot tier", SNAP, "rg-lab-backup-snaps1 &#183; beside the disk")
label((0, T_BK), C2X + 16, SNY + 96, "empty", FAINT, 12, 600)
label((T_BK, T_SNAP), C2X + 16, SNY + 82, "Take Snapshot", SNAP, 11.5)
progress(C2X + 16, SNY + 92, C2W - 32, T_BK, T_SNAP, T_SNAP, SNAP, SNAP_D)
RPY = SNY + 70


def rp_card(span, x, y, w, hue, soft, line1, line2):
    add(f'<g class="{W_(span)}"><rect x="{x}" y="{y}" width="{w}" height="54" rx="10" fill="{soft}" stroke="{hue}" stroke-width="1.3"/>'
        f'<text class="t" x="{x + 12}" y="{y + 22}" font-size="12" font-weight="800" style="fill:{hue}">{line1}</text>'
        f'<text class="t m" x="{x + 12}" y="{y + 41}" font-size="10" style="fill:{MUTED}">{line2}</text></g>')


rp_card((T_SNAP, T_STOP), C2X + 16, RPY, C2W - 32, SNAP, SNAP_D, "Recovery point 1:58:05 PM", "file-system consistent &#183; InstantRP")
rp_card((T_STOP, END), C2X + 16, RPY, C2W - 32, FAINT, SOFT, "Recovery point 1:58:05 PM", "data deleted; group removed by hand")
label((T_SNAP, P3[0]), C2X + 16, SNY + 160, "usable now, before the vault copy", SNAP, 11.5)
label((P4[0], P6[0]), C2X + 16, SNY + 160, "restores in the same zone use this", SNAP, 11.5)
label((P4[0], P6[0]), C2X + 16, SNY + 180, "tier: the fast path", SNAP, 11.5)
label((T_STOP, END), C2X + 16, SNY + 160, "the snapshot outlived", RED, 11.5)
label((T_STOP, END), C2X + 16, SNY + 180, "\"delete backup data\"", RED, 11.5)
add(f'<text class="t" x="{C2X + 16}" y="{SNY + 280}" font-size="11" style="fill:{MUTED}">kept 2 days by the policy</text>')

STY = 486
panel(C2X, STY, C2W, 210, "stlabbkp&#8230; staging", AMBER, "storage account for full-VM restores")
state((0, END), C2X + 16, STY + 70, "empty", FAINT, SOFT, w=C2W - 32)
label((P5[0], END), C2X + 16, STY + 126, "restore came from the snapshot,", AMBER, 11.5)
label((P5[0], END), C2X + 16, STY + 146, "so nothing was staged here", AMBER, 11.5)
label((0, P5[0]), C2X + 16, STY + 126, "a parking space: used only when", MUTED, 11.5, 600)
label((0, P5[0]), C2X + 16, STY + 146, "a restore pulls from the vault", MUTED, 11.5, 600)

# ---------------------------------------------------------------- column 3: the vault and the job
C3X, C3W = 654, 262
VY = 166
panel(C3X, VY, C3W, 280, "rsv-lab-backup", VAULT, "LRS &#183; soft delete always-on, 14 days")
add(f'<text class="t m" x="{C3X + 16}" y="{VY + 74}" font-size="10" style="fill:{MUTED}">pol-ledger-enhanced &#183; daily 23:00</text>')
add(f'<text class="t m" x="{C3X + 16}" y="{VY + 89}" font-size="10" style="fill:{MUTED}">snapshots 2 d &#183; vault 15 d</text>')
state((0, T_BK), C3X + 16, VY + 104, "Initial backup pending", AMBER, AMBER_D, w=C3W - 32)
state((T_BK, T_XF1), C3X + 16, VY + 104, "no vault copy yet", FAINT, SOFT, w=C3W - 32)
state((T_XF1, T_STOP), C3X + 16, VY + 104, "Snapshot and Vault", VAULT, VAULT_D, w=C3W - 32)
state((T_STOP, T_RG), C3X + 16, VY + 104, "soft deleted &#183; 14 days", RED, RED_D, w=C3W - 32)
state((T_RG, END), C3X + 16, VY + 104, "vault soft deleted too", RED, RED_D, w=C3W - 32)
label((T_XF0, T_XF1), C3X + 16, VY + 156, "Transfer data to vault", VAULT, 11.5)
progress(C3X + 16, VY + 166, C3W - 32, T_XF0, T_XF1, T_XF1, VAULT, VAULT_D)
label((T_XF1, P6[0]), C3X + 16, VY + 160, "the same point, now in a store", VAULT, 11.5)
label((T_XF1, P6[0]), C3X + 16, VY + 180, "apart from the VM's zone", VAULT, 11.5)
label((T_STOP, END), C3X + 16, VY + 160, "Undelete possible until", RED, 11.5)
label((T_STOP, END), C3X + 16, VY + 180, "4 Jan 2027, then purged", RED, 11.5)
label((T_RG, END), C3X + 16, VY + 210, "the group delete succeeded;", MUTED, 11, 600)
label((T_RG, END), C3X + 16, VY + 228, "the vault waits, hidden", MUTED, 11, 600)

JY = 466
panel(C3X, JY, C3W, 230, "Backup job", VAULT, "sub-tasks, as the portal showed them")
TASKS = [
    ("Take Snapshot", T_BK, T_SNAP, "8:10"),
    ("Transfer to vault", T_XF0, T_XF1, "18 min"),
    ("Validate Backup", T_XF1, T_VAL, "1 min"),
]
for k, (name, a, b, d) in enumerate(TASKS):
    y = JY + 80 + k * 44
    add(f'<text class="t" x="{C3X + 16}" y="{y + 17}" font-size="12" style="fill:{INK}">{name}</text>')
    state((0, a), C3X + 140, y, "not started", FAINT, SOFT, w=106)
    state((a, b), C3X + 140, y, "in progress", VAULT, VAULT_D, w=106)
    state((b, END), C3X + 140, y, f"done &#183; {d}", GREEN, GREEN_D, w=106)
add(f'<text class="t" x="{C3X + 16}" y="{JY + 214}" font-size="11" style="fill:{MUTED}">first backup of the VM: 27 min 17 s</text>')

# ---------------------------------------------------------------- column 4: what came back
C4X, C4W = 946, 230
panel(C4X, 166, C4W, 530, "What came back", GREEN, "restores, then teardown")
label((0, P4[0]), C4X + 16, 250, "nothing restored yet", FAINT, 12, 600)


def item(span, k, head, rows, hue, soft):
    y = 182 + k * 166
    g = f'<g class="{W_(span)}"><rect x="{C4X + 12}" y="{y}" width="{C4W - 24}" height="152" rx="10" fill="{soft}" stroke="{hue}" stroke-width="1.2"/>'
    g += f'<text class="t" x="{C4X + 24}" y="{y + 22}" font-size="12.5" font-weight="800" style="fill:{hue}">{head}</text>'
    for r, text in enumerate(rows):
        g += f'<text class="t" x="{C4X + 24}" y="{y + 46 + r * 24}" font-size="11.5" style="fill:{INK}">{text}</text>'
    add(g + '</g>')


item((T_MNT, END), 0, "File recovery", ["script mounts the point (iSCSI)", "mount is root-only: copy as root", "sha256sum -c &#8594; OK", "unmount, then clean leftovers"], GREEN, GREEN_D)
item((T_RV1, END), 1, "Restore VM, create new", ["2 min 14 s, from the snapshot", "new NIC &#183; no public IP", "hostname still vm-ledger-01", "sha256sum -c &#8594; OK"], GREEN, GREEN_D)
item((T_STOP, END), 2, "Teardown", ["Stop backup &#8594; delete data", "restored disk + NIC left behind", "snapshot group deleted by hand", "vault purged 4 Jan 2027"], RED, RED_D)

# ---------------------------------------------------------------- movement
VM1_R = (C1X + C1W - 20, VM1Y + 120)
SNAP_L = (C2X + 40, SNY + 130)
SNAP_R = (C2X + C2W - 30, SNY + 130)
VAULT_L = (C3X + 40, VY + 130)

# 2 snapshot
pill((T_BK + 0.004, T_SNAP), VM1_R, SNAP_L, "disk snapshot", SNAP, w=110)
# 3 copy to vault
pill((T_XF0, T_XF1), SNAP_R, VAULT_L, "copy", VAULT, w=70)
# 4 file recovery
pill((T_DEL + 0.01, T_MNT), (SNAP_L[0] + 30, SNAP_L[1]), (C1X + C1W - 40, VM1Y + 188), "iSCSI mount", SNAP, w=100)
pill((T_MNT + 0.01, T_CP), (C1X + C1W - 40, VM1Y + 180), (C1X + C1W - 40, VM1Y + 116), "copy back", GREEN, w=86)
# 5 new VM
pill((T_RV0, T_RV1), (SNAP_L[0] + 30, SNAP_L[1]), (C1X + C1W - 60, VM2Y + 60), "build VM", GREEN, w=86)
# 6 delete
pill((T_STOP - 0.01, T_STOP + 0.03), (C4X + 60, 560), (C3X + C3W - 60, VY + 118), "delete data", RED, w=100)

# ---------------------------------------------------------------- step tracker
STEPS = ["Enrolled", "Snapshot", "Vault copy", "File restore", "VM restore", "Soft delete"]
HUES = [VAULT, SNAP, VAULT, GREEN, GREEN, RED]
TL_Y, TL_H, TL_GAP = 712, 34, 8
seg_w = (W - 48 - TL_GAP * (N - 1)) / N
for i, (span, name, hue) in enumerate(zip(PH, STEPS, HUES)):
    x = 24 + i * (seg_w + TL_GAP)
    add(f'<rect x="{x}" y="{TL_Y}" width="{seg_w}" height="{TL_H}" rx="9" fill="{PANEL}" stroke="{EDGE}"/>')
    add(f'<text class="t" x="{x + 14}" y="{TL_Y + 22}" font-size="12" style="fill:{FAINT}"><tspan font-weight="800">{i + 1}</tspan>  {name}</text>')
    add(f'<g class="{win(span)}"><rect x="{x}" y="{TL_Y}" width="{seg_w}" height="{TL_H}" rx="9" fill="{hue}"/>'
        f'<text class="t" x="{x + 14}" y="{TL_Y + 22}" font-size="12" font-weight="700" style="fill:#fff"><tspan font-weight="800">{i + 1}</tspan>  {name}</text></g>')
    if i < N - 1:
        add(f'<g class="{win((span[1], END))}"><text class="t" x="{x + seg_w - 22}" y="{TL_Y + 22}" font-size="13" font-weight="800" style="fill:{hue}">&#10003;</text></g>')
css.append(f"@keyframes prog{{0%{{transform:scaleX(0)}}98.5%{{transform:scaleX(1)}}100%{{transform:scaleX(1)}}}}"
           f".prog{{animation:prog {CYCLE}s linear infinite;transform-origin:24px 0px}}")
add(f'<rect x="24" y="{TL_Y + TL_H + 6}" width="{W - 48}" height="4" rx="2" fill="{EDGE}"/>')
add(f'<rect class="anim prog" x="24" y="{TL_Y + TL_H + 6}" width="{W - 48}" height="4" rx="2" fill="{VAULT}"/>')

CAPS = [
    (P1, VAULT, "Pre-check passed, status pending:", "the policy is attached, but no data has been copied until the first run."),
    (P2, SNAP, "Instant Restore:", "the snapshot is a recovery point on its own. The vault copy is not needed to restore."),
    (P3, VAULT, "Two copies of one point:", "fast restores from the snapshot (2 days), longer keeping in the vault (15 days)."),
    (P4, GREEN, "Restore beside, not over:", "the backup appears as a second disk. You choose what to copy back."),
    (P5, GREEN, "Same zone, so the snapshot tier:", "no vault download, nothing staged. A different zone would use the vault."),
    (P6, RED, "Always-on soft delete:", "nobody, not even an admin, can make backups vanish at once. That is the point."),
]
add(f'<rect x="24" y="{H - 136}" width="{W - 48}" height="48" rx="12" fill="{PANEL}" stroke="{EDGE}"/>')
for span, hue, lead, rest in CAPS:
    add(f'<text class="{win(span)} t" x="44" y="{H - 106}" font-size="14"><tspan font-weight="800" style="fill:{hue}">{lead}</tspan> {rest}</text>')

add(f'<text class="t" x="{W / 2}" y="{H - 54}" font-size="13" text-anchor="middle">'
    f'<tspan font-weight="800" style="fill:{VAULT}">A backup is only real once restored.</tspan> '
    f'Prove it with a checksum, not by eye.</text>')
add(f'<text class="t" x="{W / 2}" y="{H - 30}" font-size="11.5" text-anchor="middle" style="fill:{MUTED}">'
    f'Times are the lab\'s real job timings (21 Dec 2026). Teal = snapshot tier, indigo = vault, green = restores, red = loss and deletion.</text>')

defs = f'''<defs>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{GRID}"/></pattern>
<filter id="lift" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#3B2F1E" flood-opacity="0.12"/></filter>
</defs>'''

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="One Linux VM holding a ledger file is enrolled in a Recovery Services vault with an Enhanced policy; at first no data is copied. '
       f'Backup now takes a snapshot beside the disk in 8 minutes, which can be restored from at once; the copy into the vault and validation finish at 27 minutes. '
       f'The ledger file is deleted, the recovery point is mounted on the VM as a second disk, the file is copied back and its checksum matches. '
       f'Restore VM builds a new VM from the snapshot in 2 minutes 14 seconds, with no public IP and the old hostname; the staging account stays empty. '
       f'At teardown the backup data and then the vault go into soft delete for 14 days, and the restored disk and NIC are left behind when the VM is deleted.">'
       f'<title>Backup and restore timeline</title>'
       f'<style>{"".join(css)}</style>{defs}' + "".join(body) + '</svg>')
open(OUT, "w", encoding="utf-8").write(svg)
print("wrote", OUT, len(svg), "bytes")
