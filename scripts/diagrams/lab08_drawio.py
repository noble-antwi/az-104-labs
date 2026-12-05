"""Builds 08-hub-spoke-bastion/diagrams/architecture-plan.drawio: the lab 08 plan.
Hub VNet with Bastion, two spokes with one VM each, peering hub to spoke,
and the open question: spoke to spoke through the hub.

Usage: python lab08_drawio.py <output.drawio> [built]
  built: the as-built version with the test results.
"""
from html import escape as e
import sys

OUT = sys.argv[1]
BUILT = len(sys.argv) > 2 and sys.argv[2] == "built"
cells = []
F = "fontFamily=Segoe UI;"


def box(id, x, y, w, h, val, style):
    cells.append(f'<mxCell id="{id}" value="{e(val)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')


def icon(id, x, y, s, img):
    box(id, x, y, s, s, "", f"image;aspect=fixed;labelBackgroundColor=none;html=1;points=[];image=img/lib/azure2/{img};")


def edge(id, src, tgt, label, color, extra="", pts=None, dashed=False, bg="#060D1F", arrows="endArrow=block;startArrow=block;"):
    p = "" if not pts else "<Array as=\"points\">" + "".join(f'<mxPoint x="{a}" y="{b}" />' for a, b in pts) + "</Array>"
    cells.append(f'<mxCell id="{id}" value="{e(label)}" style="{arrows}endFill=1;startFill=1;html=1;fontSize=12;strokeColor={color};strokeWidth=2.2;fontColor={color};labelBackgroundColor={bg};{F}{"dashed=1;" if dashed else ""}{extra}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{p}</mxGeometry></mxCell>')


CONT = lambda c: f"rounded=1;arcSize=2;whiteSpace=wrap;html=1;dashed=1;fillColor=none;strokeColor={c};strokeWidth=2;verticalAlign=top;align=left;spacingLeft=52;spacingTop=12;fontSize=14;fontStyle=1;fontColor={c};{F}"
VNET = lambda c: f"rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor=#0A1730;strokeColor={c};strokeWidth=1.8;verticalAlign=top;align=left;spacingLeft=48;spacingTop=10;fontSize=14;fontStyle=1;fontColor={c};{F}"
CARD = lambda c: f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=#08152F;strokeColor={c};strokeWidth=1.3;verticalAlign=top;align=left;spacingLeft=44;spacingTop=8;fontSize=12.5;fontColor=#E6EEF8;{F}"
NOTE = "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#3A4B66;dashed=1;fontSize=12;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;" + F
G = '<font color="#8FA3C0">'; E_ = '</font>'
HUB, BR, TR, PEER = "#2DD4E8", "#60A5FA", "#F0ABFC", "#A78BFA"

TITLE = ("Lab 08 · Hub and spoke with Bastion (as built)", "Built 28 Nov to 5 Dec 2026, torn down 5 Dec. Peering is not transitive: the hub connects each spoke to itself, not to each other.") if BUILT else ("Lab 08 · Hub and spoke with Bastion (the plan)", "One hub, two spokes, peering hub to each spoke. Bicep: VNets and VMs. Portal: peering and Bastion.")
box("title", 30, 20, 1360, 60, f'<font style="font-size:24px" color="#FFFFFF"><b>{TITLE[0]}</b></font><br><font color="#8FA3C0">{TITLE[1]}</font>', f"text;html=1;align=left;verticalAlign=top;fontSize=14;{F}")

box("you", 30, 140, 220, 160, f'<b>You (browser)</b><br>{G}portal over HTTPS 443{E_}<br><br>{G}no VM has a public IP; SSH runs inside the browser through Bastion{E_}', "rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=#0A1730;strokeColor=#8FA3C0;fontSize=12.5;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=10;" + F)

box("rg", 280, 110, 1110, 720, "rg-lab-hubspoke · East US", CONT("#5B7BA6"))
icon("rg-icon", 294, 120, 28, "general/Resource_Groups.svg")

# hub
box("hub", 560, 160, 560, 230, "vnet-hub · 10.80.0.0/16", VNET(HUB))
icon("hub-i", 572, 168, 28, "networking/Virtual_Networks.svg")
box("bas", 585, 210, 300, 150, f'<b>AzureBastionSubnet</b> · 10.80.1.0/26<br>{G}name is fixed; /26 or larger{E_}<br><br><b>bas-hub</b> · Basic SKU{" · zones 1, 2, 3" if BUILT else ""}<br>{G}+ its own public IP (the only one){E_}<br>{G}{"zone-redundant IP: no zone was refused" if BUILT else "about $0.19 an hour: build last, delete first"}{E_}', CARD(HUB))
icon("bas-i", 591, 216, 30, "networking/Bastions.svg")
box("shared", 905, 210, 195, 150, f'<b>snet-shared</b><br>10.80.0.0/24<br><br>{G}empty: where shared services (firewall, DNS) would live{E_}', CARD("#3A4B66"))

# spokes
box("sb", 320, 520, 440, 230, "vnet-spoke-branch · 10.81.0.0/16", VNET(BR))
icon("sb-i", 332, 528, 28, "networking/Virtual_Networks.svg")
box("vmb", 345, 575, 390, 150, f'<b>vm-branch-01</b> · 10.81.1.4<br>{G}snet-workload 10.81.1.0/24{E_}<br>{G}B2ats_v2 · Ubuntu · no public IP{E_}<br>{G}listens on 8080{E_}', CARD(BR))
icon("vmb-i", 351, 581, 30, "compute/Virtual_Machine.svg")

box("st", 920, 520, 440, 230, "vnet-spoke-treasury · 10.82.0.0/16", VNET(TR))
icon("st-i", 932, 528, 28, "networking/Virtual_Networks.svg")
box("vmt", 945, 575, 390, 150, f'<b>vm-treasury-01</b> · 10.82.1.4<br>{G}snet-workload 10.82.1.0/24{E_}<br>{G}B2ats_v2 · Ubuntu · no public IP{E_}<br>{G}listens on 8080{E_}', CARD(TR))
icon("vmt-i", 951, 581, 30, "compute/Virtual_Machine.svg")

# notes
box("note", 30, 340, 220, 300, f'<b>Built where</b><br>{G}Bicep (familiar): RG, 3 VNets, 2 VMs (main.bicep, network.bicep){E_}<br><br>{G}portal (new): {"6 peering links (3 pairs, one is the fix)" if BUILT else "4 peering links (2 pairs)"}, AzureBastionSubnet, Bastion{E_}<br><br>{G}{"rebuilt in Bicep: connectivity.bicep, checked with what-if" if BUILT else ""}{E_}<br><br>{G}ranges must not overlap: peering refuses overlapping VNets{E_}', NOTE)
if BUILT:
    box("q", 30, 660, 220, 140, f'<b><font color="#4ADE80">Results</font></b><br>{G}Bastion → branch, treasury: SSH ✓{E_}<br><b><font color="#F87171">branch → treasury: exit 28</font></b><br>{G}no 10.82 route, next hop None{E_}<br><b><font color="#4ADE80">after direct peering: exit 0</font></b>', "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=#0A1730;strokeColor=#4ADE80;fontSize=12;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;" + F)
else:
    box("q", 30, 660, 220, 140, f'<b><font color="#FFC04D">The test</font></b><br>{G}Bastion in the hub reaches both spoke VMs over peering?{E_}<br><br><b>branch → treasury :8080</b><br>{G}through the hub: does it pass?{E_}', "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=#3A2C10;strokeColor=#FFC04D;fontSize=12;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;" + F)

# flows
edge("e-you", "you", "bas", "HTTPS 443", "#8FA3C0", "exitX=1;exitY=0.5;entryX=0;entryY=0.3;edgeStyle=orthogonalEdgeStyle;", arrows="endArrow=block;startArrow=none;")
edge("p-b", "hub", "sb", "peering", PEER, "exitX=0.25;exitY=1;entryX=0.6;entryY=0;")
edge("p-t", "hub", "st", "peering", PEER, "exitX=0.75;exitY=1;entryX=0.4;entryY=0;")
if BUILT:
    edge("q-bt", "vmb", "vmt", "via the hub: no route (exit 28)", "#F87171", "exitX=1;exitY=0.35;entryX=0;entryY=0.35;", dashed=True, arrows="endArrow=block;startArrow=none;")
    edge("fix", "sb", "st", "the fix: direct peering (exit 0)", "#4ADE80", "exitX=0.5;exitY=1;entryX=0.5;entryY=1;edgeStyle=orthogonalEdgeStyle;", pts=[(540, 790), (1140, 790)])
else:
    edge("q-bt", "vmb", "vmt", "spoke to spoke: ?", "#FFC04D", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", dashed=True, bg="#060D1F", arrows="endArrow=block;startArrow=none;")

xml = ('<mxfile host="app.diagrams.net">\n  <diagram name="Lab 08 plan" id="lab08-plan">\n    <mxGraphModel dx="1420" dy="830" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1420" pageHeight="860" background="#060D1F" math="0" shadow="0">\n      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n        '
       + "\n        ".join(cells) + '\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(OUT, 'w', encoding='utf-8').write(xml)
print("wrote", OUT)
