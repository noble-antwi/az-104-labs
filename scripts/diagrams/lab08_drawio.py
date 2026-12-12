"""Lab 08 architecture (hub and spoke with Bastion), in the shared reference style.
Usage: python lab08_drawio.py <output.drawio> [plan]
  plan: the version drawn before building, with the test plan instead of results.
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK

PLAN = len(sys.argv) > 2 and sys.argv[2] == "plan"

a = Arch("Biira Bank · Hub-and-spoke network with Azure Bastion",
         "One hub with Bastion, two spokes peered to it, and no public IP on any VM",
         lab="AZ-104 · 08", date="5 Dec 2026", status="Plan" if PLAN else "As built")

a.scope("out", 30, 120, 190, 770, "Outside Azure", "outside")
a.tile("you", 125, 215, "general/Globe.svg", "You (browser)", "Azure portal<br>HTTPS 443<br>SSH runs inside the<br>browser via Bastion", tw=170)

a.scope("sub", 240, 120, 970, 770, "Azure subscription", "sub")
a.scope("rg", 260, 160, 930, 710, "rg-lab-hubspoke · East US", "rg")

a.scope("hub", 420, 205, 610, 255, "vnet-hub · 10.80.0.0/16", "vnet")
a.scope("bsn", 440, 250, 330, 190, "AzureBastionSubnet · 10.80.1.0/26", "snet")
a.tile("bas", 605, 300, "networking/Bastions.svg", "bas-hub", "Basic SKU" + ("" if PLAN else " · zones 1, 2, 3") + "<br>+ the only public IP<br>fixed subnet name, /26 or larger", tw=300)
a.scope("shr", 790, 250, 220, 190, "snet-shared · 10.80.0.0/24", "snet")
a.text("shr-t", 805, 300, 190, 120, "empty: where shared services such as a firewall or DNS would live", size=11, color=MUTE)

a.scope("sb", 285, 560, 400, 230, "vnet-spoke-branch · 10.81.0.0/16", "vnet")
a.tile("vmb", 485, 625, "compute/Virtual_Machine.svg", "vm-branch-01 · 10.81.1.4", "snet-workload 10.81.1.0/24<br>B2ats_v2 · Ubuntu · no public IP<br>listens on 8080", tw=260)
a.scope("st", 765, 560, 400, 230, "vnet-spoke-treasury · 10.82.0.0/16", "vnet")
a.tile("vmt", 965, 625, "compute/Virtual_Machine.svg", "vm-treasury-01 · 10.82.1.4", "snet-workload 10.82.1.0/24<br>B2ats_v2 · Ubuntu · no public IP<br>listens on 8080", tw=260)

a.edge("e-you", "you", "bas", "traffic", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", pts=[(300, 241), (300, 326)], label="HTTPS 443")
a.edge("p-b", "hub", "sb", "control", "exitX=0.2;exitY=1;entryX=0.6;entryY=0;", label="peering")
a.edge("p-t", "hub", "st", "control", "exitX=0.8;exitY=1;entryX=0.4;entryY=0;", label="peering")
if PLAN:
    a.edge("q", "vmb", "vmt", "flow", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", label="spoke to spoke: ?")
else:
    a.edge("q", "vmb", "vmt", "deny", "exitX=1;exitY=0.35;entryX=0;entryY=0.35;", label="via the hub: exit 28")
    a.edge("fix", "sb", "st", "ok", "exitX=0.5;exitY=1;entryX=0.5;entryY=1;", pts=[(485, 830), (965, 830)], label="the fix: direct peering, exit 0")
    a.num("n1", 760, 290, 1, AZURE)
    a.num("n2", 575, 520, 2, PROBE)
    a.num("n3", 725, 600, 3, BAD)
    a.num("n4", 520, 815, 4, OK)

FLOW = [
    (1, AZURE, "<b>Bastion</b> is the only public IP. The portal opens SSH to private VMs over HTTPS 443."),
    (2, PROBE, "Peering hub ↔ spoke lets Bastion in the hub reach both spoke VMs."),
    (3, BAD, "<b>Peering is not transitive.</b> branch → treasury through the hub: no 10.82 route, next hop None."),
    (4, OK, "A <b>direct spoke-to-spoke peering</b> fixed it. A real hub would use a firewall plus route tables instead."),
]
PLAN_FLOW = [
    (1, AZURE, "<b>Bastion</b> in the hub is the only public IP; the portal opens SSH over HTTPS 443."),
    (2, PROBE, "Each spoke is peered to the hub, in both directions."),
    (3, NAVY, "No VM has a public IP. Address ranges do not overlap."),
]
a.flow_panel(PLAN_FLOW if PLAN else FLOW, title="The design" if PLAN else "How it works")
a.kv_panel([
    ("Hub", "10.80.0.0/16 · Bastion subnet /26"),
    ("Spokes", "10.81.0.0/16 · 10.82.0.0/16"),
    ("Peering", "hub ↔ each spoke" + ("" if PLAN else "; then branch ↔ treasury")),
    ("Bastion", "Basic SKU · build last, delete first"),
    ("Built with", "Bicep VNets and VMs; portal peering and Bastion" + ("" if PLAN else "; rebuilt in Bicep")),
])
if PLAN:
    a.plan_panel([
        "Bastion in the hub: SSH to both spoke VMs?",
        "branch-01 → treasury-01 :8080 through the hub: pass?",
        "If not: what do the effective routes show?",
        "Overlapping ranges: would peering accept them?",
    ])
else:
    a.results_panel([
        ("Bastion SSH", "both spoke VMs reached", True),
        ("Spoke to spoke", "exit 28: no route via the hub", False),
        ("Effective routes", "no 10.82 entry, next hop None", True),
        ("Direct peering", "exit 0", True),
    ], "Validation · Dec 2026")
a.line_key([("control", "peering")] + ([("flow", "to test")] if PLAN else [("deny", "no route"), ("ok", "fixed")]))
a.save(sys.argv[1], "scripts/diagrams/lab08_drawio.py")
