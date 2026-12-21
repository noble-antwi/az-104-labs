"""Lab 11 architecture (backup and restore), in the shared reference style.
Usage: python lab11_drawio.py <output.drawio>
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK

a = Arch("Biira Bank · Backing up and restoring the ledger server",
         "One VM protected by a Recovery Services vault: a file restored in place, then the whole VM restored as a new one",
         lab="AZ-104 · 11", date="21 Dec 2026")

a.scope("out", 30, 120, 180, 770, "Outside Azure", "outside")
a.tile("admin", 120, 300, "identity/Users.svg", "Admin", "SSH from the home IP only", tw=160)

a.scope("sub", 230, 120, 980, 770, "Azure subscription", "sub")
a.scope("rg", 250, 160, 940, 510, "rg-lab-backup · East US", "rg")

# the server and its restored copy
a.scope("vnet", 275, 205, 560, 300, "vnet-lab-backup · 10.110.0.0/16", "vnet")
a.scope("snet", 295, 250, 520, 235, "snet-app · 10.110.1.0/24 · nsg-ledger", "snet")
a.scope("z1", 315, 285, 480, 185, "Availability zone 1", "zone")
a.side("vm1", 333, 318, "compute/Virtual_Machine.svg", "vm-ledger-01 · 10.110.1.4",
       "Trusted Launch · public IP<br>/srv/ledger/payments.csv + sha256", tw=330)
a.side("vm2", 333, 398, "compute/Virtual_Machine.svg", "vm-ledger-restored · 10.110.1.5",
       "built from the snapshot · no public IP<br>hostname still vm-ledger-01", tw=330)

# protection
a.tile("stage", 1010, 205, "storage/Storage_Accounts.svg", "stlabbkp…",
       "staging location · stayed empty", tw=220)
a.card("pol", 870, 345, 300, 80, "pol-ledger-enhanced",
       "Enhanced (needed for Trusted Launch)<br>daily 23:00 · snapshots 2 d · vault 15 d", accent=NAVY)
a.tile("vault", 1010, 520, "management_governance/Recovery_Services_Vaults.svg", "rsv-lab-backup",
       "LRS · soft delete always-on, 14 days", tw=220)

a.scope("rgs", 400, 690, 790, 180, "rg-lab-backup-snaps1", "rg")
a.tile("rpc", 640, 735, "compute/Restore_Points_Collections.svg", "AzureBackup_vm-ledger-01",
       "made by Azure Backup<br>instant restore snapshot, kept 2 days", tw=240)

# flows
a.edge("e-ssh", "admin", "snet", "traffic", "exitX=1;exitY=0.5;entryX=0;entryY=0.4;", label="SSH 22")
a.edge("e-pol", "pol", "z1", "control", "exitX=0;exitY=0.5;entryX=1;entryY=0.54;", label="protects")
a.edge("e-snap", "snet", "rpc", "auto", "exitX=0.1;exitY=1;entryX=0;entryY=0.5;", pts=[(347, 761)], label="1 snapshot")
a.edge("e-file", "rpc", "snet", "ok", "exitX=0.5;exitY=0;entryX=0.6635;entryY=1;")
a.edge("e-vm", "rpc", "snet", "ok", "exitX=1;exitY=0.3;entryX=0.894;entryY=1;", pts=[(760, 751)])
a.edge("e-xfer", "rpc", "vault", "auto", "exitX=1;exitY=0.7;entryX=0;entryY=0.5;", pts=[(900, 771), (900, 546)], label="2 copy to vault")

a.num("n1", 358, 595, 1, WARN)
a.num("n3", 608, 595, 3, OK)
a.num("n4", 770, 595, 4, OK)
a.num("n2", 910, 640, 2, WARN)
a.num("n5", 1060, 515, 5, BAD)

a.flow_panel([
    (1, WARN, "<b>Backup now</b> (or the 23:00 schedule) snapshots the disk into a restore point collection in its own group. Took 8 min; the point is usable at once."),
    (2, WARN, "The snapshot is copied into the <b>vault</b> and validated: 18 more min. The point is then \"Snapshot and Vault\"."),
    (3, OK, "<b>File recovery:</b> a script mounts the recovery point on the VM over iSCSI; one deleted file is copied back and <b>sha256sum</b> says OK."),
    (4, OK, "<b>Restore VM, create new:</b> same zone, so built from the snapshot in 2 min 14 s. New NIC, no public IP, staging left empty."),
    (5, BAD, "<b>Delete backup data</b> puts it in soft delete for 14 days; deleting the group soft-deleted the vault too, purged with the data."),
])
a.kv_panel([
    ("Vault", "RS0 · LRS · soft delete always-on 14 d"),
    ("Policy", "Enhanced (V2) · daily 23:00 · Central America"),
    ("Instant restore", "2 days · rg-lab-backup-snaps1"),
    ("Retention", "daily 15 days · on-demand point to 25 Dec"),
    ("Built with", "Bicep groundwork; portal protection; rebuilt in Bicep (what-if)"),
])
a.results_panel([
    ("First backup", "27 min: 8 snapshot, 18 vault, 1 validate", True),
    ("File restore", "from the snapshot tier · checksum OK", True),
    ("VM restore", "2 min 14 s · checksum OK", True),
    ("Restored VM", "old hostname · disk and NIC kept on delete", False),
    ("Bicep what-if", "policy NoChange · vault only tags", True),
], "Validation · 21 Dec 2026")
a.line_key([("traffic", "SSH"), ("control", "policy"), ("auto", "backup"), ("ok", "restore")])
a.save(sys.argv[1], "scripts/diagrams/lab11_drawio.py",
       note="All resources deleted; the vault sits in soft delete until 4 Jan 2027")
