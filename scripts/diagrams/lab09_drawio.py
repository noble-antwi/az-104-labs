"""Builds the lab 09 architecture diagram (.drawio) in an enterprise reference style:
white canvas, nested scope boundaries (subscription, region, resource group,
VNet, subnet, availability zones), official Azure icons with labels underneath,
numbered flow callouts explained in a side legend, a configuration panel, and
a title block with version and date. Styled after published Azure reference
architectures rather than the dark lab colourway.

Usage: python lab09_drawio.py <output.drawio> [built]
  built: the as-built version, with the validation results.
"""
from html import escape as e
import sys

OUT = sys.argv[1]
BUILT = len(sys.argv) > 2 and sys.argv[2] == "built"
cells = []
F = "fontFamily=Segoe UI;"

# Microsoft Fluent-like neutrals and Azure blue
INK, SUB, MUTE, LINE = "#201F1E", "#484644", "#8A8886", "#C8C6C4"
AZURE, AZ_SOFT = "#0078D4", "#EFF6FC"
PROBE = "#8764B8"
OK, OK_SOFT = "#107C10", "#F1FAF1"
NAVY = "#243A5E"
W, H = 1640, 940


def box(id, x, y, w, h, val, style):
    cells.append(f'<mxCell id="{id}" value="{e(val)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')


def icon(id, x, y, s, img):
    box(id, x, y, s, s, "", f"image;aspect=fixed;labelBackgroundColor=none;html=1;points=[];image=img/lib/azure2/{img};")


def text(id, x, y, w, h, val, size=12, align="left", color=INK, valign="top"):
    box(id, x, y, w, h, val, f"text;html=1;whiteSpace=wrap;align={align};verticalAlign={valign};fontSize={size};fontColor={color};{F}")


def scope(id, x, y, w, h, label, stroke, fill="none", dashed=True, img=None, bold=True, size=13):
    box(id, x, y, w, h, label,
        f"rounded=0;whiteSpace=wrap;html=1;{'dashed=1;dashPattern=6 4;' if dashed else ''}fillColor={fill};strokeColor={stroke};strokeWidth=1.3;"
        f"verticalAlign=top;align=left;spacingLeft={40 if img else 12};spacingTop=8;fontSize={size};fontStyle={1 if bold else 0};fontColor={SUB};{F}")
    if img:
        icon(id + "-i", x + 10, y + 7, 22, img)


def tile(id, cx, y, img, name, detail, s=52):
    """An icon with its name and detail centred underneath: the reference-architecture look."""
    icon(id, cx - s / 2, y, s, img)
    text(id + "-t", cx - 90, y + s + 4, 180, 60, f'<b>{name}</b><br><font color="{SUB}">{detail}</font>', size=11.5, align="center")


def edge(id, src, tgt, color, extra="", dashed=False, width=1.8, pts=()):
    arr = ("<Array as=\"points\">" + "".join(f'<mxPoint x="{x}" y="{y}" />' for x, y in pts) + "</Array>") if pts else ""
    cells.append(f'<mxCell id="{id}" value="" style="endArrow=block;endFill=1;html=1;rounded=0;edgeStyle=orthogonalEdgeStyle;strokeColor={color};strokeWidth={width};{"dashed=1;dashPattern=5 4;" if dashed else ""}{extra}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')


def num(id, x, y, n, fill=NAVY):
    box(id, x, y, 24, 24, str(n), f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor={fill};strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontStyle=1;fontSize=12;{F}")


PANEL = f"rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor={LINE};strokeWidth=1;align=left;verticalAlign=top;spacingLeft=14;spacingTop=10;spacingRight=10;fontSize=11.5;fontColor={INK};{F}"
G = f'<font color="{SUB}">'; E_ = '</font>'

# ---------------------------------------------------------------- title block
box("band", 0, 0, W, 6, "", f"rounded=0;fillColor={AZURE};strokeColor=none;")
text("title", 30, 22, 900, 34, "<b>Biira Bank · Web tier behind an Azure Standard Load Balancer</b>", size=22)
text("subtitle", 30, 58, 1000, 22, "Zone-redundant frontend, two web VMs in separate availability zones, HTTP health probe failover", size=13, color=SUB)
meta = [("Lab", "AZ-104 · 09"), ("Status", "As built" if BUILT else "Plan"), ("Date", "12 Dec 2026"), ("Region", "East US")]
for i, (k, v) in enumerate(meta):
    x = 1120 + i * 125
    text(f"mk{i}", x, 24, 120, 18, k.upper(), size=9.5, color=MUTE)
    text(f"mv{i}", x, 42, 120, 22, f"<b>{v}</b>", size=12.5)
box("rule", 30, 92, W - 60, 1, "", f"rounded=0;fillColor={LINE};strokeColor=none;")

# ---------------------------------------------------------------- internet
tile("users", 105, 440, "identity/Users.svg", "Customers", "Internet · HTTP 80")

# ---------------------------------------------------------------- scopes
scope("sub", 210, 120, 1000, 790, "Azure subscription", LINE, dashed=False, img="general/Subscriptions.svg")
scope("reg", 230, 165, 960, 730, "Region: East US", MUTE, img="general/Location.svg" if False else None)
scope("rg", 250, 205, 920, 675, "rg-lab-lb", MUTE, img="general/Resource_Groups.svg")

# frontend and load balancer (regional resources, outside the VNet)
tile("pip", 345, 440, "networking/Public_IP_Addresses.svg", "pip-lb-web", "Standard · static<br>zones 1, 2, 3")
tile("lb", 520, 440, "networking/Load_Balancers.svg", "lb-web", "Standard · public<br>rule-http TCP 80 → 80")

# monitoring
tile("mon", 345, 690, "management_governance/Monitor.svg", "Azure Monitor", "Health Probe Status<br>split by backend IP")

# VNet, subnet, zones
scope("vnet", 650, 245, 500, 615, "vnet-lab-lb · 10.90.0.0/16", AZURE, fill=AZ_SOFT, dashed=False, img="networking/Virtual_Networks.svg")
scope("snet", 672, 292, 456, 548, "snet-web · 10.90.1.0/24 · default outbound off", AZURE, fill="#FFFFFF", bold=False, size=12)
icon("nsg", 1086, 300, 30, "networking/Network_Security_Groups.svg")
text("nsg-t", 940, 332, 180, 30, f'<b>nsg-web</b><br>{G}on the subnet{E_}', size=10.5, align="right")

ZONES = [(1, 370, "vm-web-01", "10.90.1.4"), (2, 600, "vm-web-02", "10.90.1.5")]
for z, zy, name, ip in ZONES:
    scope(f"z{z}", 700, zy, 400, 210, f"Availability zone {z}", MUTE, bold=False, size=11.5)
    icon(f"vm{z}", 735, zy + 70, 56, "compute/Virtual_Machine.svg")
    text(f"vm{z}-t", 810, zy + 58, 280, 110,
         f'<b>{name}</b><br>{G}{ip} · static · no public IP<br>Standard_B2ats_v2 · Ubuntu 24.04<br>Trusted launch · nightly shutdown<br>lab-web.service on port 80{E_}', size=11.5)

# ---------------------------------------------------------------- flows
edge("f1", "users", "pip", NAVY, "exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
edge("f2", "pip", "lb", NAVY, "exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
# client traffic: lane x 610; probes: lane x 632; both arrive head-on at each VM
edge("f3a", "lb", "vm1", AZURE, "exitX=1;exitY=0.3;entryX=0;entryY=0.3;", pts=[(610, 456), (610, 457)])
edge("f3b", "lb", "vm2", AZURE, "exitX=1;exitY=0.3;entryX=0;entryY=0.3;", pts=[(610, 456), (610, 687)])
edge("p1", "lb", "vm1", PROBE, "exitX=1;exitY=0.8;entryX=0;entryY=0.75;", dashed=True, width=1.5, pts=[(632, 482), (632, 482)])
edge("p2", "lb", "vm2", PROBE, "exitX=1;exitY=0.8;entryX=0;entryY=0.75;", dashed=True, width=1.5, pts=[(632, 482), (632, 712)])
edge("m1", "lb", "mon", MUTE, "exitX=0;exitY=0.85;entryX=1;entryY=0.5;", dashed=True, width=1.3, pts=[(442, 484), (442, 716)])

num("n1", 190, 440, 1)
num("n2", 422, 440, 2)
num("n3", 660, 424, 3)
num("n4", 644, 580, 4, fill=PROBE)
num("n5", 1052, 302, 5)
num("n6", 452, 600, 6, fill=MUTE)

# ---------------------------------------------------------------- right panels
PX, PW = 1240, 370
flow = [
    (1, NAVY, "Customers send HTTP to one public address. They never see a VM."),
    (2, NAVY, "The frontend <b>fe-web</b> holds the zone-redundant public IP."),
    (3, AZURE, "<b>rule-http</b> hashes each new connection (5-tuple) to a healthy member of <b>pool-web</b>."),
    (4, PROBE, "<b>probe-http</b> sends HTTP GET / to each VM every 5 s from the AzureLoadBalancer tag. No 200 OK: out of the pool."),
    (5, AZURE, "<b>nsg-web</b> allows TCP 80 from Internet (the LB keeps the client IP). Default rule 65001 admits the probe."),
    (6, MUTE, "Azure Monitor records probe health per backend IP, ready for an alert rule."),
]
rows = "".join(
    f'<tr><td style="vertical-align:top;padding:4px 8px 6px 0"><span style="display:inline-block;width:20px;height:20px;border-radius:10px;background:{c};color:#fff;text-align:center;font-weight:bold;line-height:20px">{n}</span></td>'
    f'<td style="vertical-align:top;padding:4px 0 6px 0">{t}</td></tr>' for n, c, t in flow)
box("legend", PX, 120, PW, 330, f'<b style="font-size:13px">Request and health flow</b><br><table style="margin-top:6px;font-size:11.5px">{rows}</table>', PANEL)

cfg = [("Frontend", "fe-web · pip-lb-web"), ("Backend pool", "pool-web · by NIC · 2 members"),
       ("Rule", "TCP 80 → 80 · no persistence · idle 4 min · TCP reset"), ("Probe", "HTTP 80 / · 5 s · threshold 1"),
       ("Outbound SNAT", "off (use outbound rules)"), ("Built with", "Bicep: network, NSG, VMs<br>Portal, then Bicep: load balancer")]
crow = "".join(f'<tr><td style="color:{SUB};padding:2px 10px 3px 0;vertical-align:top;white-space:nowrap">{k}</td><td style="padding:2px 0 3px 0">{v}</td></tr>' for k, v in cfg)
box("cfg", PX, 465, PW, 215, f'<b style="font-size:13px">Configuration</b><table style="margin-top:6px;font-size:11px">{crow}</table>', PANEL)

if BUILT:
    res = [("Distribution", "6 requests: 02, 01, 01, 01, 02, 01 (hashed)"),
           ("Failover", "service stopped: 2 requests lost, out of pool in ~4 s"),
           ("Recovery", "back in ~6 s, no requests lost"),
           ("NSG deny", "customers timed out; probe still 100 (healthy)")]
    rrow = "".join(f'<tr><td style="color:{OK};padding:2px 10px 3px 0;white-space:nowrap;vertical-align:top"><b>✓ {k}</b></td><td style="padding:2px 0 3px 0">{v}</td></tr>' for k, v in res)
    box("res", PX, 695, PW, 165, f'<b style="font-size:13px">Validation · 12 Dec 2026</b><table style="margin-top:6px;font-size:11px">{rrow}</table>',
        PANEL.replace("fillColor=#FFFFFF;strokeColor=" + LINE, f"fillColor={OK_SOFT};strokeColor={OK}"))
else:
    box("res", PX, 695, PW, 165, f'<b style="font-size:13px">Test plan</b><br>{G}1. curl the frontend 6 times: who answers?<br>2. stop lab-web on vm-web-01: what happens, how fast?<br>3. start it again: how fast is it back?<br>4. deny 80 from Internet: what does the probe show?{E_}', PANEL)

# line legend + footer
box("lg1", PX, 875, 34, 1, "", f"rounded=0;fillColor={AZURE};strokeColor={AZURE};strokeWidth=2;")
text("lg1t", PX + 40, 866, 110, 20, "client traffic", size=10.5, color=SUB)
box("lg2", PX + 140, 875, 34, 1, "", f"rounded=0;fillColor=none;strokeColor={PROBE};strokeWidth=2;dashed=1;")
text("lg2t", PX + 180, 866, 110, 20, "health probe", size=10.5, color=SUB)
box("lg3", PX + 270, 875, 30, 1, "", f"rounded=0;fillColor=none;strokeColor={MUTE};dashed=1;")
text("lg3t", PX + 306, 866, 80, 20, "metrics", size=10.5, color=SUB)
text("foot", 30, 912, 1200, 20, "Generated by scripts/diagrams/lab09_drawio.py · Microsoft Azure architecture icons · All resources deleted after the lab", size=10, color=MUTE)

xml = (f'<mxfile host="app.diagrams.net">\n  <diagram name="Lab 09" id="lab09">\n    <mxGraphModel dx="{W}" dy="{H}" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" background="#FFFFFF" math="0" shadow="0">\n      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n        '
       + "\n        ".join(cells) + '\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(OUT, 'w', encoding='utf-8').write(xml)
print("wrote", OUT)
