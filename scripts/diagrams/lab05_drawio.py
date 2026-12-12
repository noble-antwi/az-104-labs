"""Lab 05 architecture (Entra users and groups), in the shared reference style.
Usage: python lab05_drawio.py <output.drawio>
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK, ENTRA

a = Arch("Biira Bank · Users, guests and nested groups in Microsoft Entra ID",
         "Six staff in two team groups, nested in one group that holds a single Azure role",
         lab="AZ-104 · 05", date="19 Nov 2026")

a.scope("entra", 30, 120, 800, 770, "Microsoft Entra ID · biira.online", "entra")
a.card("mem", 55, 165, 370, 135, "6 member users (l5-*)",
       "created with Microsoft Graph, POST /users per CSV row<br>(the portal bulk job failed)<br>all disabled · usage location US<br>department: Branch Operations or Treasury", ENTRA, img="identity/Users.svg")
a.card("gst", 445, 165, 365, 135, "2 B2B guests",
       "UPN: email, @ becomes _, then #EXT#@…onmicrosoft.com<br>invite email off · password stays in their home tenant<br><font color='#D13438'>in no group: no Azure access</font>", MUTE, img="identity/External_Identities.svg")

a.scope("all", 55, 325, 755, 335, "L5-All-Staff · security · assigned · nested     direct members 2 · all members 8", "plain")
a.card("br", 80, 375, 345, 255, "L5-Branch-Operations", "security · assigned<br><br>Ama Mensah · Branch Manager<br>Kofi Boateng · Teller<br>Efua Asante · Customer Service Officer", OK, img="identity/Groups.svg")
a.card("tr", 445, 375, 345, 255, "L5-Treasury", "security · assigned<br><br>Yaw Darko · Treasury Analyst<br>Akosua Owusu · Treasury Analyst<br>Kwame Adjei · Head of Treasury", WARN, img="identity/Groups.svg")

a.card("iac", 55, 690, 755, 80, "Bicep copies (Microsoft Graph extension)", "L5-IaC-Branch-Operations · L5-IaC-Treasury · L5-IaC-All-Staff<br>same members (users looked up as existing), same nesting", NAVY)
a.card("trap", 55, 790, 755, 70, "Exam trap: group-based licensing ignores nested groups", "a licence given to L5-All-Staff would reach nobody; Azure roles do follow nesting", BAD)

a.scope("sub", 850, 120, 360, 770, "Azure subscription", "sub")
a.scope("rg1", 870, 165, 320, 330, "rg-lab-vm · East US", "rg")
a.card("rd", 890, 215, 280, 110, "Reader (built-in)", "assigned to: L5-All-Staff (group)<br>one assignment, six people", OK)
a.card("chk", 890, 345, 280, 125, "Check access: Kofi Boateng", "Reader on rg-lab-vm<br>assigned to L5-All-Staff<br>Kofi → Branch-Operations → All-Staff", MUTE)
a.scope("rg2", 870, 520, 320, 200, "rg-lab-entra-iac · East US", "rg")
a.card("rd2", 890, 570, 280, 90, "Reader → L5-IaC-All-Staff", "reader.bicep · empty group, free", OK)

a.edge("e-all", "all", "rd", "ok", "exitX=1;exitY=0.2;entryX=0;entryY=0.5;", pts=[(840, 392), (840, 270)], label="holds Reader")
a.edge("e-iac", "iac", "rd2", "ok", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", pts=[(845, 730), (845, 615)], label="holds Reader")

a.num("n1", 786, 158, 1, MUTE)
a.num("n2", 786, 318, 2, ENTRA)
a.num("n3", 1146, 208, 3, OK)
a.num("n4", 1146, 338, 4)
a.num("n5", 786, 783, 5, BAD)

a.flow_panel([
    (1, MUTE, "<b>A guest is a pointer, not an account.</b> It signs in at home; our tenant stores no password."),
    (2, ENTRA, "L5-All-Staff holds two groups and no people: <b>direct members 2, all members 8</b>."),
    (3, OK, "One Reader assignment to the nested group covers <b>six people two levels down</b>."),
    (4, NAVY, "<b>Check access</b> on Kofi names the group the role came from."),
    (5, BAD, "Nesting works for Azure roles, <b>not for group-based licensing</b>."),
])
a.kv_panel([
    ("Users", "6 · disabled · created through Graph"),
    ("Guests", "2 · invite email off · no group"),
    ("Groups", "3 · security · assigned membership"),
    ("Nesting", "All-Staff contains Branch Operations, Treasury"),
    ("Role", "Reader on rg-lab-vm to L5-All-Staff"),
    ("Built with", "Graph script and portal, then Bicep"),
])
a.results_panel([
    ("Guest home", "signs in at their own tenant", True),
    ("Member count", "direct 2, all 8", True),
    ("Inheritance", "Kofi has Reader via All-Staff", True),
    ("Portal bulk", "failed five times; Graph worked first time", False),
], "Validation · Nov 2026")
a.line_key([("ok", "role assignment")])
a.save(sys.argv[1], "scripts/diagrams/lab05_drawio.py", note="rg-lab-vm deleted 19 Nov 2026; users and groups kept for the P2 trial")
