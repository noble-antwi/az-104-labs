"""Lab 04 architecture (custom RBAC role), in the shared reference style.
Usage: python lab04_drawio.py <output.drawio>
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK, ENTRA

a = Arch("Biira Bank · A least-privilege custom role, tested on both planes",
         "Defined at the subscription, assigned on one resource group, tested against delete, login and sudo",
         lab="AZ-104 · 04", date="14 Nov 2026")

a.scope("entra", 30, 120, 330, 770, "Microsoft Entra ID · biira.online", "entra")
a.tile("user", 195, 200, "identity/Users.svg", "lab-vmop@biira.online", "test user · password + MFA")
a.tile("mi", 195, 430, "identity/Managed_Identities.svg", "vm-lab-01 identity", "system-assigned · no secret<br>born and deleted with the VM")

a.scope("sub", 380, 120, 830, 770, "Azure subscription", "sub")
a.card("custom", 405, 165, 380, 150, "Custom role definitions · assignable at the subscription",
       "Lab VM Operator (portal) · Lab VM Operator (IaC) (Bicep)<br><br>"
       "<font color='#107C10'>✓ virtualMachines/read · start · deallocate · restart · powerOff</font><br>"
       "<font color='#D13438'>✕ write · delete · no wildcard</font>", AZURE)
a.card("builtin", 805, 165, 385, 150, "Built-in roles",
       "<b>Virtual Machine User Login</b>: login/action (shell, no sudo)<br><br>Read for comparison, not assigned:<br>"
       "Virtual Machine Contributor (virtualMachines/*)<br>Virtual Machine Administrator Login (sudo)", PROBE)

a.scope("rg", 400, 345, 790, 525, "rg-lab-vm · East US", "rg")
a.card("asg", 425, 400, 400, 130, "Role assignments to lab-vmop",
       "Lab VM Operator · management plane<br>Lab VM Operator (IaC) · management plane<br>Virtual Machine User Login · data plane<br>the user's only roles anywhere in the tenant", OK)
a.tile("vm", 1000, 400, "compute/Virtual_Machine.svg", "vm-lab-01", "from lab 03 · Ubuntu 24.04<br>extension: AADSSHLoginForLinux")
a.card("mgmt", 425, 610, 360, 130, "Management plane (actions)",
       "<font color='#107C10'>✓ start: allowed</font><br><font color='#D13438'>✕ delete: 403, no delete action</font><br>"
       "<font color='#D13438'>✕ NIC and IPs not visible (not in the role)</font>", AZURE)
a.card("data", 805, 610, 360, 130, "Data plane (dataActions)",
       "<font color='#D13438'>✕ Entra SSH before User Login</font><br><font color='#107C10'>✓ Entra SSH after User Login</font><br>"
       "<font color='#D13438'>✕ sudo: not in the sudoers file</font>", PROBE)

a.edge("e-user", "user", "asg", "ok", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", pts=[(388, 226), (388, 465)], label="holds")
a.edge("e-cus", "custom", "asg", "control", "exitX=0.5;exitY=1;entryX=0.4;entryY=0;", label="defines")
a.edge("e-bi", "builtin", "asg", "control", "exitX=0.2;exitY=1;entryX=1;entryY=0.25;", pts=[(882, 432)], label="defines")
a.edge("e-app", "asg", "vm", "ok", "exitX=1;exitY=0.7;entryX=0;entryY=0.5;", pts=[(900, 491), (900, 426)], label="applies to")
a.edge("e-mi", "mi", "vm", "identity", "exitX=1;exitY=0.5;entryX=1;entryY=0.5;", pts=[(372, 456), (372, 575), (1160, 575), (1160, 426)], label="identity of")

a.num("n1", 760, 158, 1, AZURE)
a.num("n2", 760, 603, 2, BAD)
a.num("n3", 795, 640, 3)
a.num("n4", 1140, 603, 4, PROBE)
a.num("n5", 220, 420, 5, ENTRA)

a.flow_panel([
    (1, AZURE, "Built-in roles are wide by wildcard: VM Contributor's <b>virtualMachines/*</b> includes delete. The custom role lists 5 actions, no wildcard."),
    (2, BAD, "The portal offered Delete; <b>Azure refused it</b> (403). The check is on the request, not the menu."),
    (3, NAVY, "<b>Management and data plane are separate locks.</b> A role that can start the VM cannot log in to it."),
    (4, PROBE, "Entra SSH needs <b>Virtual Machine User Login</b> (shell) or Administrator Login (shell + sudo)."),
    (5, ENTRA, "The VM's system-assigned identity and the AADSSHLoginForLinux extension let Entra decide who logs in."),
])
a.kv_panel([
    ("Custom role", "Lab VM Operator · 5 actions"),
    ("Assignable", "the subscription"),
    ("Assigned on", "rg-lab-vm"),
    ("Test user", "lab-vmop · password + MFA"),
    ("Login role", "Virtual Machine User Login"),
    ("Built with", "Portal, then Bicep (Lab VM Operator (IaC))"),
])
a.results_panel([
    ("Contributor", "can delete: virtualMachines/*", True),
    ("Operator delete", "403 AuthorizationFailed", True),
    ("Entra SSH", "denied until User Login was added", True),
    ("sudo", "not in the sudoers file", True),
], "Validation · Nov 2026")
a.line_key([("ok", "assignment"), ("control", "defines"), ("identity", "identity")])
a.save(sys.argv[1], "scripts/diagrams/lab04_drawio.py", note="rg-lab-vm deleted 19 Nov 2026; the role definitions and test user remain (free)")
