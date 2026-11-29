from html import escape as e
import sys
OUT = sys.argv[1]
cells = []
F = "fontFamily=Segoe UI;"


def box(id, x, y, w, h, val, style):
    cells.append(f'<mxCell id="{id}" value="{e(val)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')


def icon(id, x, y, s, img):
    box(id, x, y, s, s, "", f"image;aspect=fixed;labelBackgroundColor=none;html=1;points=[];image=img/lib/azure2/{img};")


def edge(id, src, tgt, label, color, extra="", pts=None, dashed=False, bg="#060D1F", end="block"):
    p = "" if not pts else "<Array as=\"points\">" + "".join(f'<mxPoint x="{a}" y="{b}" />' for a, b in pts) + "</Array>"
    cells.append(f'<mxCell id="{id}" value="{e(label)}" style="endArrow={end};endFill=1;html=1;fontSize=11;strokeColor={color};strokeWidth=2;fontColor={color};labelBackgroundColor={bg};{F}{"dashed=1;" if dashed else ""}{extra}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{p}</mxGeometry></mxCell>')


CONT = lambda c: f"rounded=1;arcSize=2;whiteSpace=wrap;html=1;dashed=1;fillColor=none;strokeColor={c};strokeWidth=2;verticalAlign=top;align=left;spacingLeft=52;spacingTop=12;fontSize=14;fontStyle=1;fontColor={c};{F}"
SUB = lambda c: f"rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor=#0A1730;strokeColor={c};strokeWidth=1.8;verticalAlign=top;align=left;spacingLeft=16;spacingTop=8;fontSize=14;fontStyle=1;fontColor={c};{F}"
VM = lambda c: f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=#08152F;strokeColor={c};strokeWidth=1.3;verticalAlign=top;align=left;spacingLeft=44;spacingTop=8;fontSize=12.5;fontColor=#E6EEF8;{F}"
NSG = "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=#1A1530;strokeColor=#A78BFA;strokeWidth=1.3;verticalAlign=top;align=left;spacingLeft=12;spacingTop=6;fontSize=11.5;fontColor=#E6EEF8;" + F
G = '<font color="#8FA3C0">'; E_ = '</font>'
GR = '<font color="#2BD99F">'; RD = '<font color="#FF6B5E">'

box("title", 30, 20, 1360, 60, '<font style="font-size:24px" color="#FFFFFF"><b>Lab 07 · Three-tier virtual network (as built)</b></font><br><font color="#8FA3C0">Each tier accepts traffic only from the tier in front of it. Tested 28 Nov 2026, then torn down.</font>', f"text;html=1;align=left;verticalAlign=top;fontSize=14;{F}")

box("home", 30, 140, 200, 150, f'<b>You (home)</b><br>{G}SSH from your public IP{E_}<br><br>{G}only web-01 has a public IP; app and db are reached through it (SSH jump){E_}', "rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=#0A1730;strokeColor=#8FA3C0;fontSize=12.5;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=10;" + F)

box("rg", 270, 110, 1120, 690, "rg-lab-3tier · East US · deleted 28 Nov 2026", CONT("#2DD4E8"))
icon("rg-icon", 284, 120, 28, "general/Resource_Groups.svg")
box("vnet", 295, 160, 1075, 625, f'vnet-lab-3tier · 10.70.0.0/16', "rounded=1;arcSize=2;whiteSpace=wrap;html=1;dashed=1;fillColor=none;strokeColor=#5B7BA6;strokeWidth=1.5;verticalAlign=top;align=left;spacingLeft=48;spacingTop=8;fontSize=13.5;fontStyle=1;fontColor=#C8D6EA;" + F)
icon("vnet-icon", 306, 167, 28, "networking/Virtual_Networks.svg")

# subnets (columns)
cols = [("web", "snet-web · 10.70.1.0/24", "#2BD99F", 320), ("app", "snet-app · 10.70.2.0/24", "#FFC04D", 675), ("db", "snet-db · 10.70.3.0/24", "#FF6B5E", 1030)]
for k, title, c, x in cols:
    box(f"s-{k}", x, 210, 325, 555, title, SUB(c))

# NSGs (top of each subnet)
box("n-web", 335, 250, 295, 120, f'<b><font color="#A78BFA">nsg-web</font></b> (on the subnet)<br>{GR}allow 22 from your IP{E_}<br>{GR}allow 80 from Internet{E_}<br>{G}defaults: allow VNet, deny the rest{E_}', NSG)
box("n-app", 690, 250, 295, 120, f'<b><font color="#A78BFA">nsg-app</font></b> (on the subnet)<br>{GR}allow 8080 from snet-web{E_}<br>{GR}allow 22 from snet-web (jump){E_}<br>{RD}deny other VNet traffic{E_}', NSG)
box("n-db", 1045, 250, 295, 120, f'<b><font color="#A78BFA">nsg-db</font></b> (on the subnet)<br>{GR}allow 5432 from snet-app{E_}<br>{GR}allow 22 from snet-web (jump){E_}<br>{RD}deny other VNet traffic{E_}', NSG)
for k, x in (("web", 345), ("app", 700), ("db", 1055)):
    icon(f"ni-{k}", x + 255, 258, 24, "networking/Network_Security_Groups.svg")

# VMs
box("vm-web", 345, 420, 275, 90, f'<b>vm-web-01</b> · 10.70.1.4<br>{G}+ public IP (the only one){E_}<br>{G}listens on 80{E_}', VM("#2BD99F"))
box("vm-app1", 700, 420, 275, 90, f'<b>vm-app-01</b> · 10.70.2.4<br>{G}listens on 8080{E_}', VM("#FFC04D"))
box("vm-app2", 700, 600, 275, 90, f'<b>vm-app-02</b> · 10.70.2.5<br>{G}listens on 8080 · healthy (control test){E_}', VM("#FFC04D"))
box("vm-db", 1055, 420, 275, 90, f'<b>vm-db-01</b> · 10.70.3.4<br>{G}listens on 5432 (a stand-in database port){E_}', VM("#FF6B5E"))
for k, x, y in (("vm-web", 351, 428), ("vm-app1", 706, 428), ("vm-app2", 706, 608), ("vm-db", 1061, 428)):
    icon(k + "-i", x, y, 30, "compute/Virtual_Machine.svg")

box("note", 335, 560, 295, 190, f'<b>Built where</b><br>{G}portal: VNet, 3 subnets (private), 3 NSGs, rules, subnet links{E_}<br>{G}Bicep: the 4 VMs (vms.bicep){E_}<br>{G}Bicep rebuild: network-iac.bicep, all rules incl. 4000{E_}<br><br>{G}251 usable IPs per /24: Azure keeps .0 to .3 and .255{E_}', "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#3A4B66;dashed=1;fontSize=11.5;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;" + F)
box("q", 1045, 545, 295, 210, f'<b><font color="#FFC04D">Results</font></b><br>{GR}web → app :8080 passed (nsg-app 100){E_}<br>{GR}app → db :5432 passed (nsg-db 100){E_}<br>{RD}web → db :5432 blocked (nsg-db 4000){E_}<br>{RD}home → app: private IP, no route{E_}<br><br><b>app-01 → app-02 :8080: <font color="#FF6B5E">blocked</font></b><br>{G}nsg-app 4000. Subnet NSGs filter same-subnet traffic (IP flow verify agrees).{E_}', "rounded=1;arcSize=5;whiteSpace=wrap;html=1;fillColor=#3A2C10;strokeColor=#FFC04D;fontSize=11.5;fontColor=#E6EEF8;align=left;verticalAlign=top;spacingLeft=12;spacingTop=8;" + F)

# flows
edge("f-ssh", "home", "vm-web", "SSH 22 + HTTP 80", "#2BD99F", "exitX=1;exitY=0.5;entryX=0;entryY=0.3;edgeStyle=orthogonalEdgeStyle;", pts=[(300, 215), (300, 447)], bg="#060D1F")
edge("f-wa", "vm-web", "vm-app1", "8080 ✓", "#2BD99F", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", bg="#0A1730")
edge("f-ad", "vm-app1", "vm-db", "5432 ✓", "#2BD99F", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", bg="#0A1730")
edge("f-wd", "vm-web", "vm-db", "web → db 5432 ✗", "#FF6B5E", "exitX=0.5;exitY=0;entryX=0.5;entryY=0;edgeStyle=orthogonalEdgeStyle;", pts=[(482, 395), (1192, 395)], dashed=True, bg="#0A1730")
edge("f-aa", "vm-app1", "vm-app2", "same subnet ✗", "#FF6B5E", "exitX=0.5;exitY=1;entryX=0.5;entryY=0;", dashed=True, bg="#0A1730")

xml = ('<mxfile host="app.diagrams.net">\n  <diagram name="Lab 07 architecture" id="lab07-architecture">\n    <mxGraphModel dx="1420" dy="830" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1420" pageHeight="830" background="#060D1F" math="0" shadow="0">\n      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n        '
       + "\n        ".join(cells) + '\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
open(OUT, 'w', encoding='utf-8').write(xml)
print("wrote", OUT)

