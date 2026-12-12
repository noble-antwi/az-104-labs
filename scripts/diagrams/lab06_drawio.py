"""Lab 06 architecture (Azure Files share), in the shared reference style.
Usage: python lab06_drawio.py <output.drawio>
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK, ENTRA

a = Arch("Biira Bank · An Azure Files share, reached three ways",
         "Blocked from home on 445, HTTPS from the portal with an Entra role, SMB from a VM until the keys were switched off",
         lab="AZ-104 · 06", date="21 Nov 2026")

a.scope("out", 30, 120, 300, 770, "Outside Azure", "outside")
a.card("lap", 50, 170, 260, 110, "Your laptop · home network", "<font color='#D13438'>outbound 445 blocked</font><br>Test-NetConnection :445 = False", BAD, img="general/Dev_Console.svg")
a.card("por", 50, 320, 260, 200, "Azure portal (you) · HTTPS 443", "Owner on the subscription:<br>management plane only<br><br><font color='#107C10'>+ Storage File Data Privileged Reader</font><br>on the account: list and download, no write", OK, img="general/Globe.svg")

a.scope("sub", 350, 120, 860, 770, "Azure subscription", "sub")
a.scope("rg", 370, 160, 820, 470, "rg-lab-files · East US", "rg")
a.scope("vnet", 390, 210, 360, 395, "vnet-lab-files · 10.60.0.0/16", "vnet")
a.scope("snet", 410, 255, 320, 330, "snet-clients · 10.60.0.0/24", "snet")
a.tile("vm", 570, 310, "compute/Virtual_Machine.svg", "vm-files-01", "Standard_B2ats_v2 · Ubuntu 24.04<br>cloud-init: cifs-utils · SSH from my IP<br>mount -t cifs → /media/branch-docs<br>user = account, password = key", tw=300)

a.tile("st", 900, 215, "storage/Storage_Accounts.svg", "stlabfilesnoble01", "StorageV2 · LRS · TLS 1.2<br>shared key ON → OFF · Entra default ON", tw=260)
a.card("share", 790, 350, 380, 88, "branch-docs · file share", "Transaction optimized · soft delete 7 days<br>7 files incl. from-linux.txt (written over SMB)", AZURE, img="general/Storage_Container.svg")
a.card("snap", 790, 455, 380, 80, "Snapshot · before policy v2", "policy.txt = Version 1 · restored over Version 2", NAVY, img="compute/Disks_Snapshots.svg")

a.scope("rg2", 370, 650, 820, 220, "rg-lab-files-iac · East US", "rg")
a.card("iac", 395, 700, 770, 110, "stlabfilesnoble02 · files-iac.bicep, the end state in one deployment",
       "born with shared key access OFF and Entra as the portal default · branch-docs · Privileged Reader to me<br>"
       "<font color='#107C10'>opened straight into Microsoft Entra user account, no key needed</font>", OK, img="storage/Storage_Accounts.svg")

a.edge("e-lap", "lap", "st", "deny", "exitX=1;exitY=0.3;entryX=0.5;entryY=0;", pts=[(342, 203), (342, 196), (900, 196)], label="SMB 445: blocked")
a.cross("x1", 340, 185)
a.edge("e-vm", "vm", "share", "auto", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", pts=[(770, 336), (770, 394)], label="SMB 445 + key")
a.edge("e-por", "por", "share", "ok", "exitX=1;exitY=0.5;entryX=1;entryY=0.5;", pts=[(345, 420), (345, 618), (1180, 618), (1180, 394)], label="HTTPS 443 · Entra + role")

a.num("n1", 286, 163, 1, BAD)
a.num("n2", 1146, 448, 2, NAVY)
a.num("n3", 286, 313, 3, OK)
a.num("n4", 640, 300, 4, WARN)
a.num("n5", 1146, 343, 5, BAD)
a.num("n6", 1146, 693, 6, OK)

a.flow_panel([
    (1, BAD, "Home networks block outbound <b>445</b>, so SMB from the laptop never reached Azure. HTTPS 443 is never blocked."),
    (2, NAVY, "The <b>snapshot</b> froze policy.txt at Version 1 and restored it over Version 2."),
    (3, OK, "Owner could not list the share without the key. <b>Storage File Data Privileged Reader</b> gave list and download, no write."),
    (4, WARN, "From a VM inside Azure, 445 is open: the share mounted with the <b>account key</b>, one password for every file."),
    (5, BAD, "<b>Keys off:</b> the open mount died (Host is down) and the remount failed (error 13)."),
    (6, OK, "The Bicep end state starts with keys off and Entra as the portal default."),
])
a.kv_panel([
    ("Account", "StorageV2 · LRS · TLS 1.2"),
    ("Share", "branch-docs · Transaction optimized"),
    ("Protection", "soft delete 7 days · one snapshot"),
    ("Data role", "Storage File Data Privileged Reader (me)"),
    ("Key access", "on for the SMB test, then off"),
    ("Built with", "Bicep base, portal share, Bicep end state"),
])
a.results_panel([
    ("445 from home", "TcpTestSucceeded: False", True),
    ("Snapshot", "kept Version 1", True),
    ("Owner, no key", "cannot list the data", True),
    ("Keys off", "mount died, remount error 13", True),
], "Validation · Nov 2026")
a.line_key([("ok", "Entra role"), ("auto", "storage key"), ("deny", "blocked")])
a.save(sys.argv[1], "scripts/diagrams/lab06_drawio.py")
