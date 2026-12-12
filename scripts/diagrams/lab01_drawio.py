"""Lab 01 architecture (governance and tagging), in the shared reference style.
Usage: python lab01_drawio.py <output.drawio>
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK

a = Arch("Biira Bank · Governance with Azure Policy, tags and locks",
         "Four policy assignments, one resource group, a delete lock, and the order Azure applies them in",
         lab="AZ-104 · 01", date="26 Oct 2026")

a.scope("sub", 30, 120, 1180, 770, "Azure subscription", "sub")

# policy assignments, left column
a.card("p1", 60, 175, 360, 78, "P1 · Modify", "Inherit a tag from the resource group if missing<br>tag: costCenter · scope: resource group", AZURE, img="management_governance/Policy.svg")
a.card("p2", 60, 270, 360, 78, "P2 · Deny", "Require a tag on resources<br>tag: costCenter · scope: resource group", BAD, img="management_governance/Policy.svg")
a.card("p3", 60, 365, 360, 78, "P3 · Deny", "Require a tag on resources<br>tag: owner · scope: resource group", BAD, img="management_governance/Policy.svg")
a.card("mi", 60, 470, 360, 70, "P1 managed identity", "system-assigned · lets P1 write tags<br>given Contributor; Tag Contributor would do", PROBE, img="identity/Managed_Identities.svg")
a.card("p4", 60, 700, 360, 78, "P4 · Deny", "Allowed locations: East US only<br>scope: the whole subscription", BAD, img="management_governance/Policy.svg")

# the resource group
a.scope("rg", 470, 160, 715, 520, "rg-lab-governance-tagging · East US", "rg")
a.card("tags", 495, 205, 400, 72, "Resource group tags", "costCenter=it-lab · owner=noble · environment=lab<br>purpose=lab · lab=governance-tagging · autoDelete=true", NAVY, img="general/Tags.svg")
a.card("lock", 915, 205, 245, 72, "lock-no-delete", "CanNotDelete · the group and everything in it · Owners too", WARN)

a.tile("vb", 590, 345, "networking/Virtual_Networks.svg", "vnet-before", "created before the rules<br>no tags · flagged non-compliant")
a.tile("vt", 800, 345, "networking/Virtual_Networks.svg", "vnet-p1-test · vnet-p2-test", "sent untagged<br>P1 added costCenter, P2 passed")
a.tile("vo", 1020, 345, "networking/Virtual_Networks.svg", "vnet-p3-ok", "owner given<br>allowed")
a.card("log", 495, 540, 665, 112, "Activity log, every create request", "1. <b>Modify</b> (P1 adds costCenter)  →  2. <b>'deny' Policy action</b> checks (P2, P3)<br>With P1 set to Do not enforce, P2 refused the same request: RequestDisallowedByPolicy<br>A remediation task for vnet-before failed on P3 until owner was added by hand", MUTE, img="management_governance/Activity_Log.svg")

# the refused region
a.tile("vw", 800, 735, "networking/Virtual_Networks.svg", "vnet-westus", "never created: refused by P4")
a.cross("vwx", 820, 733)

a.edge("e1", "p1", "rg", "traffic", "exitX=1;exitY=0.5;entryX=0;entryY=0.1;", pts=[(445, 214), (445, 212)])
a.edge("e2", "p2", "rg", "deny", "exitX=1;exitY=0.5;entryX=0;entryY=0.25;", pts=[(445, 309), (445, 290)])
a.edge("e3", "p3", "rg", "deny", "exitX=1;exitY=0.5;entryX=0;entryY=0.45;", pts=[(445, 404), (445, 394)])
a.edge("e4", "mi", "p1", "identity", "exitX=0;exitY=0.5;entryX=0;entryY=0.5;", pts=[(45, 505), (45, 214)])
a.edge("e5", "p4", "vw", "deny", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;")

a.num("n1", 556, 318, 1)
a.num("n2", 600, 318, 2, MUTE)
a.num("n3", 766, 318, 3, AZURE)
a.num("n4", 735, 712, 4, BAD)
a.num("n5", 1135, 210, 5, WARN)

a.flow_panel([
    (1, NAVY, "Resource group tags do <b>not</b> flow down: vnet-before had none. Inheriting one takes a policy (P1), one per tag name."),
    (2, MUTE, "A new policy <b>flags</b> old resources within minutes but changes them only on their next update, or by a remediation task."),
    (3, AZURE, "<b>Modify runs before Deny.</b> P1 adds costCenter to the request, so P2 passes. With P1 off, P2 denies."),
    (4, BAD, "P4 sits on the subscription: any region but East US is refused before anything is built."),
    (5, WARN, "The CanNotDelete lock blocks deletion for everyone, Owners included, and nothing else."),
])
a.kv_panel([
    ("P1", "Modify · inherit costCenter from the RG"),
    ("P2 · P3", "Deny · require costCenter · require owner"),
    ("P4", "Deny · allowed locations East US"),
    ("Identity", "system-assigned, for P1 only (untick it for Deny)"),
    ("Lock", "CanNotDelete on the resource group"),
    ("Built with", "Portal, then Bicep (rg-lab-governance-tagging-iac)"),
])
a.results_panel([
    ("Inheritance", "RG tags did not reach vnet-before", True),
    ("Not retroactive", "flagged at once, changed only on update", True),
    ("Order", "Modify first, then Deny: P2 passed", True),
    ("Teardown", "delete refused until the lock came off", True),
], "Validation · Oct 2026")
a.line_key([("traffic", "modify"), ("deny", "deny"), ("identity", "identity")])
a.save(sys.argv[1], "scripts/diagrams/lab01_drawio.py")
