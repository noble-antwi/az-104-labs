"""Lab 07 architecture (three-tier VNet), in the shared reference style.
Usage: python lab07_drawio.py <output.drawio> [plan]
  plan: the version drawn before building, with the test plan instead of results.
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK

PLAN = len(sys.argv) > 2 and sys.argv[2] == "plan"
WEB, APP, DB = OK, WARN, BAD

a = Arch("Biira Bank · Three-tier network segmentation with subnet NSGs",
         "Each tier accepts traffic only from the tier in front of it",
         lab="AZ-104 · 07", date="28 Nov 2026", status="Plan" if PLAN else "As built")

a.scope("out", 30, 120, 190, 770, "Outside Azure", "outside")
a.tile("you", 125, 215, "general/Dev_Console.svg", "You (home)", "SSH 22 + HTTP 80<br>to web-01 only<br>app and db through a<br>jump from web-01", tw=170)

a.scope("sub", 240, 120, 970, 770, "Azure subscription", "sub")
a.scope("rg", 260, 160, 930, 710, "rg-lab-3tier · East US", "rg")
a.scope("vnet", 280, 205, 890, 645, "vnet-lab-3tier · 10.70.0.0/16", "vnet")

cols = [("web", "snet-web · 10.70.1.0/24", 300), ("app", "snet-app · 10.70.2.0/24", 590), ("db", "snet-db · 10.70.3.0/24", 880)]
for k, t, x in cols:
    a.scope(f"s-{k}", x, 250, 270, 580, t, "snet")

a.card("n-web", 315, 295, 240, 95, "nsg-web", "<font color='#107C10'>100 allow 22 from my IP</font><br><font color='#107C10'>110 allow 80 from Internet</font><br>defaults: VNet in, rest denied", WEB, img="networking/Network_Security_Groups.svg")
a.card("n-app", 605, 295, 240, 95, "nsg-app", "<font color='#107C10'>100 allow 8080 from snet-web</font><br><font color='#107C10'>110 allow 22 from snet-web</font><br><font color='#D13438'>4000 deny VirtualNetwork</font>", APP, img="networking/Network_Security_Groups.svg")
a.card("n-db", 895, 295, 240, 95, "nsg-db", "<font color='#107C10'>100 allow 5432 from snet-app</font><br><font color='#107C10'>110 allow 22 from snet-web</font><br><font color='#D13438'>4000 deny VirtualNetwork</font>", DB, img="networking/Network_Security_Groups.svg")

a.tile("web", 435, 450, "compute/Virtual_Machine.svg", "vm-web-01 · 10.70.1.4", "listens on 80<br>+ the only public IP", tw=220)
a.tile("app1", 725, 450, "compute/Virtual_Machine.svg", "vm-app-01 · 10.70.2.4", "listens on 8080", tw=220)
a.tile("app2", 725, 650, "compute/Virtual_Machine.svg", "vm-app-02 · 10.70.2.5", "listens on 8080<br>same subnet as app-01", tw=220)
a.tile("db", 1015, 450, "compute/Virtual_Machine.svg", "vm-db-01 · 10.70.3.4", "listens on 5432<br>a stand-in database port", tw=220)

a.card("ip", 315, 650, 240, 100, "Addressing", "each /24 has 251 usable IPs<br>Azure keeps .0 to .3 and .255<br>so the first VM is .4", MUTE)

a.edge("f-you", "you", "web", "traffic", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", pts=[(290, 241), (290, 476)], label="22 · 80")
if PLAN:
    a.edge("f-wa", "web", "app1", "flow", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", label="8080 ?")
    a.edge("f-ad", "app1", "db", "flow", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", label="5432 ?")
    a.edge("f-wd", "web", "db", "control", "exitX=0.5;exitY=0;entryX=0.5;entryY=0;", pts=[(435, 420), (1015, 420)], label="web → db 5432 ?")
    a.edge("f-aa", "app1", "app2", "control", "exitX=1;exitY=0.8;entryX=1;entryY=0.5;", pts=[(810, 492), (810, 676)], label="?")
else:
    a.edge("f-wa", "web", "app1", "ok", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", label="8080 ✓")
    a.edge("f-ad", "app1", "db", "ok", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", label="5432 ✓")
    a.edge("f-wd", "web", "db", "deny", "exitX=0.5;exitY=0;entryX=0.5;entryY=0;", pts=[(435, 420), (1015, 420)], label="web → db 5432 ✕ (nsg-db 4000)")
    a.edge("f-aa", "app1", "app2", "deny", "exitX=1;exitY=0.8;entryX=1;entryY=0.5;", pts=[(810, 492), (810, 676)], label="✕ nsg-app 4000")
    a.num("n1", 580, 440, 1, OK)
    a.num("n2", 870, 440, 2, OK)
    a.num("n3", 1130, 405, 3, BAD)
    a.num("n4", 830, 640, 4, BAD)
    a.num("n5", 200, 205, 5, NAVY)

FLOW = [
    (1, OK, "web → app on 8080 is let in by <b>nsg-app 100</b>, which names snet-web as the source."),
    (2, OK, "app → db on 5432 is let in by <b>nsg-db 100</b>."),
    (3, BAD, "web → db is caught by <b>4000 deny VirtualNetwork</b>. Without it, default rule 65000 would allow the whole VNet."),
    (4, BAD, "<b>A subnet NSG also filters traffic inside its own subnet:</b> app-01 → app-02 was refused."),
    (5, NAVY, "Only web-01 has a public IP. app and db are private and reached by SSH through web-01."),
]
PLAN_FLOW = [
    (1, OK, "Each tier gets its own subnet and its own NSG, linked to the subnet."),
    (2, WARN, "nsg-app and nsg-db name the tier in front as the only allowed source."),
    (3, BAD, "A custom <b>4000 deny VirtualNetwork</b> sits under those allows in app and db."),
    (4, NAVY, "Only web-01 gets a public IP; app and db are reached by SSH through it."),
]
a.flow_panel(PLAN_FLOW if PLAN else FLOW, title="The design" if PLAN else "How it works")
a.kv_panel([
    ("VNet", "10.70.0.0/16 · three /24 subnets"),
    ("NSGs", "one per subnet, linked to the subnet"),
    ("Custom deny", "4000 deny VirtualNetwork (app, db)"),
    ("VMs", "4 · B-series Ubuntu · one public IP"),
    ("Built with", "Portal network, Bicep VMs; network rebuilt in Bicep"),
])
if PLAN:
    a.plan_panel([
        "web-01 → app-01 :8080 and app-01 → db-01 :5432: pass?",
        "web-01 → db-01 :5432: pass or blocked, and by which rule?",
        "app-01 → app-02 :8080, same subnet: does the NSG apply?",
        "home → app-01 private IP: any route?",
    ])
else:
    a.results_panel([
        ("web → app", "passed (nsg-app 100)", True),
        ("app → db", "passed (nsg-db 100)", True),
        ("web → db", "blocked (nsg-db 4000)", True),
        ("Same subnet", "blocked: my prediction was wrong", False),
    ], "Validation · Nov 2026")
a.line_key([("traffic", "inbound"), ("ok", "allowed"), ("deny", "blocked")] if not PLAN else [("traffic", "inbound"), ("flow", "to test"), ("control", "open question")])
a.save(sys.argv[1], "scripts/diagrams/lab07_drawio.py")
