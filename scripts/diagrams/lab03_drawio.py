"""Lab 03 architecture (VM deep dive), in the shared reference style.
Usage: python lab03_drawio.py <output.drawio>
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK

a = Arch("Biira Bank · Anatomy of one Linux VM and what bills when it stops",
         "One VM is seven resources. Two of them keep billing while the VM is deallocated",
         lab="AZ-104 · 03", date="14 Nov 2026")

a.scope("sub", 30, 120, 900, 770, "Azure subscription", "sub")
a.scope("out", 950, 120, 260, 770, "Outside Azure", "outside")
a.scope("rg", 50, 160, 860, 710, "rg-lab-vm · East US", "rg")
a.scope("vnet", 70, 205, 560, 645, "vnet-lab-vm · 10.30.0.0/16", "vnet")
a.scope("snet", 90, 250, 520, 580, "snet-eastus-1 · 10.30.0.0/24 · .0 to .3 and .255 reserved, so the VM gets .4", "snet")

a.tile("nic", 190, 340, "networking/Network_Interfaces.svg", "NIC vm-lab-01791", "private IP 10.30.0.4<br>kept on deallocate · free")
a.tile("vm", 450, 340, "compute/Virtual_Machine.svg", "vm-lab-01", "Ubuntu 24.04 · Standard_D2s_v3<br>2 vCPU · 8 GiB · Trusted Launch<br>SSH key only, password off<br>compute bills until deallocated")
a.tile("nsg", 190, 590, "networking/Network_Security_Groups.svg", "vm-lab-01-nsg", "100 · allow TCP 22 from one IP<br>65500 · DenyAllInBound · free")
a.card("tmp", 330, 600, 260, 84, "Temporary disk · 16 GiB · /mnt", "on the physical host, part of the size<br>not a resource of its own<br>wiped on deallocate", BAD)

a.tile("pip", 770, 215, "networking/Public_IP_Addresses.svg", "vm-lab-01-ip", "Standard · static<br>bills while deallocated")
a.tile("disk", 770, 440, "compute/Disks.svg", "OS disk · 30 GiB", "Standard HDD · apart from the host<br>survives deallocate · still bills")
a.tile("sch", 770, 670, "general/Scheduler.svg", "shutdown-computevm-vm-lab-01", "daily 01:00 · deallocates · free")

a.tile("lap", 1080, 215, "general/Dev_Console.svg", "Admin laptop", "one home IP<br>private key stays here")

a.edge("e-ssh", "lap", "pip", "flow", "exitX=0;exitY=0.5;entryX=1;entryY=0.5;", label="SSH · TCP 22")
a.edge("e-nat", "pip", "nic", "traffic", "exitX=0;exitY=0.5;entryX=0.5;entryY=0;", pts=[(700, 241), (700, 305), (190, 305)], label="to 10.30.0.4")
a.edge("e-att", "nic", "vm", "traffic", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", label="attached")
a.edge("e-nsg", "nsg", "nic", "control", "exitX=0;exitY=0.5;entryX=0;entryY=0.5;", pts=[(110, 616), (110, 366)], label="guards")
a.edge("e-boot", "disk", "vm", "flow", "exitX=0;exitY=0.5;entryX=1;entryY=0.4;", pts=[(660, 466), (660, 361)], label="boots from")
a.edge("e-sch", "sch", "vm", "auto", "exitX=0;exitY=0.5;entryX=1;entryY=0.9;", pts=[(615, 696), (615, 387)], label="deallocate 01:00")

a.num("n1", 482, 330, 1)
a.num("n2", 800, 660, 2, WARN)
a.num("n3", 576, 590, 3, BAD)
a.num("n4", 800, 205, 4, WARN)
a.num("n5", 222, 330, 5, AZURE)

a.flow_panel([
    (1, NAVY, "<b>One VM is seven resources:</b> the VM, OS disk, NIC, public IP, NSG, VNet and the shutdown schedule."),
    (2, WARN, "<b>Only Azure stops the bill.</b> Shutting down inside Linux leaves it Stopped and billing; deallocating (portal, CLI, 01:00 schedule) stops compute."),
    (3, BAD, "The temporary disk lives on the host: <b>/mnt was wiped</b> by deallocate. The OS disk survived."),
    (4, WARN, "While deallocated, the <b>OS disk and the static public IP still bill</b>. The rest cost nothing."),
    (5, AZURE, "IPs belong to the NIC and the public IP resource: <b>10.30.0.4 and the public IP both survived</b>."),
])
a.kv_panel([
    ("Size", "Standard_D2s_v3 (the portal kept its default)"),
    ("Image", "Ubuntu 24.04 · Trusted Launch"),
    ("Sign-in", "SSH key (ed25519), password off"),
    ("Inbound", "none at build, later 22 from one IP"),
    ("Safety net", "auto-shutdown daily at 01:00"),
    ("Built with", "Portal, then Bicep"),
])
a.results_panel([
    ("Deallocated", "OS disk and public IP still billed", True),
    ("OS shutdown", "Stopped, not deallocated: still billing", False),
    ("Temp disk", "file gone; OS disk file survived", True),
    ("Private IP", "stayed 10.30.0.4: it belongs to the NIC", False),
], "Validation · Nov 2026")
a.line_key([("traffic", "network"), ("flow", "attached / SSH"), ("auto", "schedule")])
a.save(sys.argv[1], "scripts/diagrams/lab03_drawio.py")
