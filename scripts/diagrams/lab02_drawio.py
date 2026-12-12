"""Lab 02 architecture (storage tiers), in the shared reference style.
Usage: python lab02_drawio.py <output.drawio>
"""
import sys
from archstyle import Arch, AZURE, BAD, WARN, PROBE, NAVY, MUTE, OK

a = Arch("Biira Bank · Blob storage tiers, lifecycle and rehydration",
         "Where a file lives, what it costs to keep, and what it takes to get it back",
         lab="AZ-104 · 02", date="11 Nov 2026")

a.scope("sub", 30, 120, 900, 770, "Azure subscription", "sub")
a.scope("out", 950, 120, 260, 770, "Outside Azure", "outside")
a.scope("rg", 50, 160, 860, 710, "rg-lab-storage-tiers · East US", "rg")

a.tile("st", 150, 215, "storage/Storage_Accounts.svg", "stlabtiersnoble01", "StorageV2 · Standard LRS<br>default tier Hot<br>shared key OFF<br>anonymous OFF · TLS 1.2", tw=170)

a.scope("ctr", 270, 200, 620, 330, "Container: tiers · private", "plain")
a.card("hot", 290, 240, 290, 56, "report-hot", "Hot · no minimum stay", WARN)
a.card("cool", 590, 240, 280, 56, "report-cool", "Cool · 30-day minimum", AZURE)
a.card("cold", 290, 306, 290, 56, "report-cold", "Cold · 90-day minimum", NAVY)
a.card("arc", 590, 306, 280, 56, "report-archive", "Archive → High priority: ~37 min", PROBE)
a.card("arcs", 290, 372, 580, 56, "report-archive-standard", "Archive → Standard priority: ~3 h 15 min · offline until then", PROBE)
a.card("lc", 290, 438, 580, 56, "lc-1 · lc-2 · lc-3", "Hot → Cool → Cold → Archive, one step per daily lifecycle run", MUTE)

a.card("life", 290, 560, 600, 70, "Lifecycle management · runs once a day", "tier-by-age: Cool after 30 days · Archive after 180<br>fast-demo (prefix lc-): Cool 1 day · Cold 2 · Archive 3", WARN, img="general/Scheduler.svg")

a.tile("rd", 150, 420, "identity/Users.svg", "Storage Blob Data Reader", "one user · scope: container<br>read only, no upload")

a.tile("eg", 420, 700, "integration/Event_Grid_Topics.svg", "Event Grid system topic", "BlobTierChanged<br>LifecyclePolicyCompleted")
a.tile("la", 720, 700, "integration/Logic_Apps.svg", "la-tier-alerts", "Logic App · Consumption")

a.card("sas", 965, 205, 230, 120, "Anyone with the SAS URL", "user delegation SAS, signed with Entra<br>read report-hot · 1 hour · HTTPS<br>one changed character: refused", OK)
a.tile("ntfy", 1080, 560, "general/Globe.svg", "ntfy.sh", "private topic")
a.tile("ph", 1080, 715, "general/Mobile.svg", "Phone", "push alert")

a.edge("e-st", "st", "ctr", "flow", "exitX=1;exitY=0.5;entryX=0;entryY=0.1;", label="holds")
a.edge("e-life", "life", "ctr", "auto", "exitX=0.5;exitY=0;entryX=0.5;entryY=1;", label="moves blobs")
a.edge("e-rd", "rd", "ctr", "ok", "exitX=1;exitY=0.5;entryX=0;entryY=0.75;", label="read")
a.edge("e-sas", "sas", "ctr", "ok", "exitX=0;exitY=0.5;entryX=1;entryY=0.2;", label="read one file")
a.edge("e-ev", "st", "eg", "flow", "exitX=0;exitY=0.5;entryX=0;entryY=0.5;", pts=[(60, 241), (60, 726)])
a.edge("e-tr", "eg", "la", "flow", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", label="trigger")
a.edge("e-post", "la", "ntfy", "flow", "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", label="HTTP POST")
a.edge("e-push", "ntfy", "ph", "flow", "exitX=1;exitY=0.5;entryX=1;entryY=0.5;", pts=[(1170, 586), (1170, 741)], label="push")

a.num("n1", 556, 230, 1, WARN)
a.num("n2", 846, 296, 2, PROBE)
a.num("n3", 866, 550, 3, WARN)
a.num("n4", 108, 410, 4, OK)
a.num("n5", 1172, 195, 5, OK)
a.num("n6", 560, 690, 6)

a.flow_panel([
    (1, WARN, "The same file in four tiers. Hot, Cool and Cold open instantly; <b>only the bill differs</b>."),
    (2, PROBE, "<b>Archive is offline, not slow.</b> Rehydrate straight to an online tier: High ~37 min, Standard ~3 h 15 min."),
    (3, WARN, "Lifecycle moves blobs by age, once a day. Leaving Cold early adds an <b>Early Delete</b> charge, not a block."),
    (4, OK, "With keys off, Owner could not list a file. <b>Storage Blob Data Reader</b> on the container restored read only."),
    (5, OK, "A <b>user delegation SAS</b>, signed with Entra, shared one file for one hour with no key."),
    (6, NAVY, "Tier changes raise Event Grid events; the Logic App posts them to a phone."),
])
a.kv_panel([
    ("Account", "StorageV2 · Standard LRS · default Hot"),
    ("Security", "shared key OFF · anonymous OFF · TLS 1.2"),
    ("Container", "tiers · private"),
    ("Lifecycle", "tier-by-age 30/180 days · fast-demo 1/2/3 days"),
    ("Alerts", "Event Grid → Logic App → ntfy.sh"),
    ("Built with", "Portal, then Bicep"),
])
a.results_panel([
    ("Rehydration", "no stepping through tiers: straight to online", True),
    ("Minimum stays", "charged, not enforced (Cold Early Delete)", False),
    ("Owner, keys off", "could not read: data needs a data role", True),
    ("Whole lab", "about 1.2 cents", True),
], "Validation · Nov 2026")
a.line_key([("flow", "events"), ("ok", "data access"), ("auto", "automation")])
a.save(sys.argv[1], "scripts/diagrams/lab02_drawio.py")
