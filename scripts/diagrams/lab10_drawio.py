"""Lab 10 architecture (monitoring and alerting), in the shared reference style.
Usage: python lab10_drawio.py <output.drawio>
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK, ENTRA

a = Arch("Biira Bank · Monitoring and alerting for the web tier",
         "A metric alert on the health probe and a log alert on syslog, both notifying through one action group",
         lab="AZ-104 · 10", date="21 Dec 2026")

a.scope("out", 30, 120, 180, 770, "Outside Azure", "outside")
a.tile("cust", 120, 200, "general/Globe.svg", "Customers", "HTTP 80", tw=160)
a.tile("oncall", 120, 690, "identity/Users.svg", "On call", "email inbox", tw=160)

a.scope("sub", 230, 120, 980, 770, "Azure subscription", "sub")
a.scope("rg", 250, 160, 940, 710, "rg-lab-monitor · East US", "rg")

# web tier: lab 09's load balancer and VMs
a.tile("lb", 360, 205, "networking/Load_Balancers.svg", "lb-web", "Standard · public<br>probe HTTP / every 5 s<br>outbound rule out-web", tw=180)
a.scope("vnet", 480, 190, 690, 250, "vnet-lab-monitor · 10.100.0.0/16", "vnet")
a.scope("snet", 500, 235, 650, 185, "snet-web · 10.100.1.0/24", "snet")
for i, (name, ip, z) in enumerate([("vm-web-01", "10.100.1.4", 1), ("vm-web-02", "10.100.1.5", 2)]):
    x = 520 + i * 320
    a.scope(f"z{z}", x, 270, 300, 135, f"Availability zone {z}", "zone")
    a.side(f"vm{z}", x + 18, 305, "compute/Virtual_Machine.svg", f"{name} · {ip}",
           "lab-web.service on 80<br>Azure Monitor Agent<br>system-assigned identity", tw=210)

# metric path (a state)
a.tile("met", 360, 545, "management_governance/Monitor.svg", "Platform metric", "Health Probe Status<br>per backend IP", tw=170)
a.card("al-m", 480, 540, 250, 80, "alert-lb-probe-down",
       "probe &lt; 100 · every 1 min over 1 min<br>Sev 1 · auto-resolve", accent=AZURE)

# log path (an event)
a.card("dcr", 900, 520, 270, 78, "dcr-lab-syslog", "Linux syslog · daemon, Info and above<br>both VMs → law-lab-monitor", accent=WARN)
a.tile("law", 1035, 640, "analytics/Log_Analytics_Workspaces.svg", "law-lab-monitor", "Log Analytics · Syslog table", tw=190)
a.card("al-l", 480, 700, 250, 92, "alert-lab-web-stopped",
       "KQL: systemd \"Stopped lab-web\"<br>&gt; 0 rows · every 1 min over 5 min<br>Sev 2 · split by Computer", accent=WARN)

a.card("ag", 270, 700, 200, 64, "ag-lab-oncall", "Global · email · common schema", accent=NAVY)

# flows
a.edge("e-c", "cust", "lb", "traffic", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
a.edge("e-p", "lb", "snet", "control", "exitX=1;exitY=0.5;entryX=0;entryY=0.4;", label="probe")
a.edge("e-m", "lb", "met", "meta", "exitX=0;exitY=0.5;entryX=0;entryY=0.5;", pts=[(290, 231), (290, 571)])
a.edge("e-ma", "met", "al-m", "meta", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;")
a.edge("e-s", "snet", "dcr", "auto", "exitX=0.85;exitY=1;entryX=0.5;entryY=0;", label="syslog")
a.edge("e-w", "dcr", "law", "auto", "exitX=0.5;exitY=1;entryX=0.5;entryY=0;")
a.edge("e-q", "law", "al-l", "auto", "exitX=0;exitY=0.5;entryX=1;entryY=0.5;", pts=[(870, 666), (870, 746)], label="query")
a.edge("e-ag1", "al-m", "ag", "flow", "exitX=0;exitY=0.85;entryX=0.9;entryY=0;", pts=[(450, 608)])
a.edge("e-ag2", "al-l", "ag", "flow", "exitX=0;exitY=0.35;entryX=1;entryY=0.5;")
a.edge("e-mail", "ag", "oncall", "flow", "exitX=0;exitY=0.5;entryX=1;entryY=0.5;", label="email")

a.num("n1", 205, 200, 1, AZURE)
a.num("n2", 278, 400, 2, MUTE)
a.num("n3", 1080, 445, 3, WARN)
a.num("n4", 925, 680, 4, WARN)
a.num("n5", 258, 760, 5, NAVY)

a.flow_panel([
    (1, AZURE, "Customers reach two VMs through <b>lb-web</b>; its probe checks lab-web on each VM every 5 s."),
    (2, MUTE, "Azure records the probe result per backend IP as a free <b>platform metric</b>. The metric alert watches a <b>state</b>: is the probe answering now?"),
    (3, WARN, "The <b>Azure Monitor Agent</b> on each VM, signed in with its managed identity, ships daemon syslog to the workspace as the <b>DCR</b> says."),
    (4, WARN, "The log alert runs KQL every minute for systemd's \"Stopped lab-web\" line: an <b>event</b>."),
    (5, NAVY, "Both rules call one <b>action group</b>, which emails on call when an alert fires and when it resolves."),
])
a.kv_panel([
    ("Metric alert", "DipAvailability &lt; 100 · PT1M / PT1M · Sev 1"),
    ("Log alert", "Count &gt; 0 · PT1M / PT5M · Sev 2 · stateful"),
    ("DCR", "daemon · Info and above · agent v1.6"),
    ("Workspace", "pay as you go · 30 days"),
    ("Built with", "Bicep web tier; portal monitoring; rebuilt in Bicep (what-if)"),
])
a.results_panel([
    ("Time to alert", "metric and log both 2½ to 3½ min", True),
    ("Email", "same minute the alert fired", True),
    ("Stateless log alert", "one stop, four alerts, never resolved", False),
    ("Event vs state", "log alert resolved, site still down", False),
    ("Bicep what-if", "only names and tags differ", True),
], "Validation · 20-21 Dec 2026")
a.line_key([("traffic", "customers"), ("control", "probe"), ("meta", "metric"), ("auto", "logs"), ("flow", "notify")])
a.save(sys.argv[1], "scripts/diagrams/lab10_drawio.py")
