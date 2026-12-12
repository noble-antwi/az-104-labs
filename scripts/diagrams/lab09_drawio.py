"""Builds 09-load-balancer-failover/diagrams/architecture-plan.drawio: the lab 09 plan.
A public Standard load balancer in front of two web VMs in different zones,
with a health probe deciding which VMs get traffic.

Usage: python lab09_drawio.py <output.drawio> [built]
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


def edge(id, src, tgt, label, color, extra="", dashed=False, arrows="endArrow=block;startArrow=none;"):
    cells.append(f'<mxCell id="{id}" value="{e(label)}" style="{arrows}endFill=1;startFill=1;html=1;fontSize=12;strokeColor={color};strokeWidth=2.2;fontColor={color};labelBackgroundColor=#060D1F;{F}{"dashed=1;" if dashed else ""}{extra}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry" /></mxCell>')


CONT = lambda c: f"rounded=1;arcSize=2;whiteSpace=wrap;html=1;dashed=1;fillColor=none;strokeColor={c};strokeWidth=2;verticalAlign=top;align=left;spacingLeft=52;spacingTop=12;fontSize=14;fontStyle=1;fontColor={c};{F}"
VNET = lambda c: f"rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor=#0A1730;strokeColor={c};strokeWidth=1.8;verticalAlign=top;align=left;spacingLeft=48;spacingTop=10;fontSize=14;fontStyle=1;fontColor={c};{F}"
CARD = lambda c: f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=#08152F;strokeColor={c};strokeWidth=1.3;verticalAlign=top;align=left;spacingLeft=44;spacingTop=8;fontSize=12.5;fontColor=#E6EEF8;{F}"
NOTE = "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#3A4B66;dashed=1;fontSize=12;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;" + F
G = '<font color="#8FA3C0">'; E_ = '</font>'
LB, VNETC, VM1, VM2, NSG = "#2DD4E8", "#5B7BA6", "#60A5FA", "#F0ABFC", "#A78BFA"

TITLE = ("Lab 09 · Load balancer failover (as built)", "Two web VMs in two zones behind one public IP. The health probe decides who gets traffic.") if BUILT else ("Lab 09 · Load balancer failover (the plan)", "Two web VMs in two zones behind one public IP. Bicep: network and VMs. Portal: the load balancer.")
box("title", 30, 20, 1360, 60, f'<font style="font-size:24px" color="#FFFFFF"><b>{TITLE[0]}</b></font><br><font color="#8FA3C0">{TITLE[1]}</font>', f"text;html=1;align=left;verticalAlign=top;fontSize=14;{F}")

box("you", 30, 150, 220, 130, f'<b>Customers (internet)</b><br>{G}curl http://&lt;load balancer IP&gt;{E_}<br><br>{G}only ever see one address{E_}', "rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=#0A1730;strokeColor=#8FA3C0;fontSize=12.5;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=10;" + F)

box("rg", 280, 110, 1110, 700, "rg-lab-lb · East US", CONT("#5B7BA6"))
icon("rg-icon", 294, 120, 28, "general/Resource_Groups.svg")

# load balancer
box("lb", 320, 160, 1040, 200, "lb-web · Standard, public", VNET(LB))
icon("lb-i", 332, 168, 28, "networking/Load_Balancers.svg")
box("fe", 345, 210, 230, 125, f'<b>Frontend IP</b><br>pip-lb-web<br>{G}Standard, static, zones 1, 2, 3{E_}<br>{G}the one public address{E_}', CARD(LB))
icon("fe-i", 351, 216, 30, "networking/Public_IP_Addresses.svg")
box("rule", 595, 210, 230, 125, f'<b>Load-balancing rule</b><br>TCP 80 → 80<br>{G}to healthy pool members only{E_}', CARD(LB))
box("probe", 845, 210, 230, 125, f'<b>Health probe</b><br>HTTP 80, path /<br>{G}every 5 seconds{E_}<br>{G}"are you answering?"{E_}', CARD(LB))
box("pool", 1095, 210, 240, 125, f'<b>Backend pool</b><br>vm-web-01, vm-web-02<br>{G}by NIC{E_}', CARD(LB))

# vnet + VMs
box("vnet", 320, 410, 1040, 380, "vnet-lab-lb · 10.90.0.0/16 · snet-web 10.90.1.0/24", VNET(VNETC))
icon("vnet-i", 332, 418, 28, "networking/Virtual_Networks.svg")
box("nsg", 345, 465, 300, 100, f'<b>nsg-web</b> (on the subnet)<br>{G}100: allow TCP 80 from Internet{E_}<br>{G}65001: AzureLoadBalancer (the probe){E_}', CARD(NSG))
icon("nsg-i", 351, 471, 30, "networking/Network_Security_Groups.svg")
box("z1", 680, 465, 320, 300, "Zone 1", VNET("#3A4B66"))
box("z2", 1020, 465, 320, 300, "Zone 2", VNET("#3A4B66"))
box("vm1", 700, 520, 280, 130, f'<b>vm-web-01</b> · 10.90.1.4<br>{G}B2ats_v2 · Ubuntu · no public IP{E_}<br>{G}lab-web.service on port 80{E_}<br>{G}"hello from vm-web-01"{E_}', CARD(VM1))
icon("vm1-i", 706, 526, 30, "compute/Virtual_Machine.svg")
box("vm2", 1040, 520, 280, 130, f'<b>vm-web-02</b> · 10.90.1.5<br>{G}B2ats_v2 · Ubuntu · no public IP{E_}<br>{G}lab-web.service on port 80{E_}<br>{G}"hello from vm-web-02"{E_}', CARD(VM2))
icon("vm2-i", 1046, 526, 30, "compute/Virtual_Machine.svg")

# notes
box("note", 30, 320, 220, 290, f'<b>Built where</b><br>{G}Bicep (familiar): RG, VNet, subnet, NSG, 2 VMs in zones 1 and 2 (main.bicep, web.bicep){E_}<br><br>{G}portal (new): load balancer, frontend IP, backend pool, health probe, rule{E_}<br><br>{G}no SSH needed: the service is stopped with az vm run-command{E_}', NOTE)
if BUILT:
    box("q", 30, 630, 220, 170, f'<b><font color="#4ADE80">Results (12 Dec 2026)</font></b><br>{G}6 curls: both VMs answered, hashed, not round robin{E_}<br>{G}lab-web stopped: 2 requests lost, out of the pool in ~4 s{E_}<br>{G}restarted: back in ~6 s, nothing lost{E_}<br>{G}NSG deny: customers timed out, probe still 100{E_}', "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=#0A1730;strokeColor=#4ADE80;fontSize=12;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;" + F)
else:
    box("q", 30, 630, 220, 170, f'<b><font color="#FFC04D">The test</font></b><br>{G}curl the frontend IP 6 times: who answers?{E_}<br><br><b>stop lab-web on vm-web-01</b><br>{G}(the VM stays on): what happens, and how fast?{E_}', "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=#3A2C10;strokeColor=#FFC04D;fontSize=12;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;" + F)

# flows
edge("e-you", "you", "fe", "HTTP 80", "#8FA3C0", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;edgeStyle=orthogonalEdgeStyle;")
edge("t1", "lb", "vm1", "traffic", LB, "exitX=0.55;exitY=1;entryX=0.5;entryY=0;")
edge("t2", "lb", "vm2", "traffic", LB, "exitX=0.85;exitY=1;entryX=0.5;entryY=0;")
edge("p1", "probe", "vm1", "probe", "#FFC04D", "exitX=0.3;exitY=1;entryX=0.8;entryY=0;", dashed=True)
edge("p2", "probe", "vm2", "probe", "#FFC04D", "exitX=0.7;exitY=1;entryX=0.2;entryY=0;", dashed=True)

xml = ('<mxfile host="app.diagrams.net">\n  <diagram name="Lab 09" id="lab09">\n    <mxGraphModel dx="1420" dy="830" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1420" pageHeight="830" background="#060D1F" math="0" shadow="0">\n      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n        '
       + "\n        ".join(cells) + '\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(OUT, 'w', encoding='utf-8').write(xml)
print("wrote", OUT)
