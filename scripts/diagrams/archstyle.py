"""Shared drawing kit for the az-104-labs architecture diagrams (draw.io).

Every lab's architecture diagram uses this so they all read as one set, in
the style of published Azure reference architectures:

  * white canvas, Azure-blue top band, title block with lab / status / date / region
  * nested scope boundaries: subscription > region > resource group > VNet >
    subnet > availability zone, plus Entra ID and "outside Azure" scopes
  * official Azure icons with the name and key settings underneath
  * numbered callouts on the drawing, explained in a legend panel on the right
  * a configuration panel and a validation (results) panel
  * a line-style key and a footer naming the generating script

The main drawing area is x 30..1210; the right-hand column is x 1240..1610.

Usage from a lab script:
    from archstyle import Arch
    a = Arch("Title", "Subtitle", lab="AZ-104 · 03", date="14 Nov 2026")
    a.scope(...); a.tile(...); a.edge(...); a.num(...)
    a.flow_panel([...]); a.kv_panel(...); a.results_panel([...]); a.line_key([...])
    a.save(out_path, "scripts/diagrams/lab03_drawio.py")
Render: python render_drawio.py <in.drawio> <out.png> 1640 940 "#FFFFFF"
"""
from html import escape as _e

F = "fontFamily=Segoe UI;"
INK, SUB, MUTE, LINE = "#201F1E", "#484644", "#8A8886", "#C8C6C4"
AZURE, AZ_SOFT = "#0078D4", "#EFF6FC"
NAVY = "#243A5E"
PROBE = "#8764B8"          # control / health / identity paths
OK, OK_SOFT = "#107C10", "#F1FAF1"
BAD, BAD_SOFT = "#D13438", "#FDF3F4"
WARN, WARN_SOFT = "#CA5010", "#FFF8F0"
ENTRA = "#5C2D91"
W, H = 1640, 940
PX, PW = 1240, 370

LINES = {  # name: (colour, dashed, width)
    "traffic": (AZURE, False, 1.8),
    "flow": (NAVY, False, 1.8),
    "control": (PROBE, True, 1.5),
    "identity": (ENTRA, True, 1.5),
    "deny": (BAD, True, 1.6),
    "ok": (OK, False, 1.8),
    "auto": (WARN, True, 1.5),
    "meta": (MUTE, True, 1.3),
}

SCOPES = {  # kind: (stroke, fill, dashed, bold, size, icon)
    "sub": (LINE, "none", False, True, 13, "general/Subscriptions.svg"),
    "region": (MUTE, "none", True, True, 13, None),
    "rg": (MUTE, "none", True, True, 13, "general/Resource_Groups.svg"),
    "vnet": (AZURE, AZ_SOFT, False, True, 13, "networking/Virtual_Networks.svg"),
    "snet": (AZURE, "#FFFFFF", True, False, 12, None),
    "zone": (MUTE, "none", True, False, 11.5, None),
    "entra": (ENTRA, "#F7F4FB", False, True, 13, "identity/Azure_Active_Directory.svg"),
    "outside": (MUTE, "#FAF9F8", True, True, 13, "general/Globe.svg"),
    "plain": (LINE, "#FFFFFF", False, True, 12.5, None),
}


class Arch:
    def __init__(self, title, subtitle, lab, date, status="As built", region="East US"):
        self.cells = []
        self.box("band", 0, 0, W, 6, "", f"rounded=0;fillColor={AZURE};strokeColor=none;")
        self.text("title", 30, 22, 1060, 34, f"<b>{title}</b>", size=22)
        self.text("subtitle", 30, 58, 1060, 22, subtitle, size=13, color=SUB)
        for i, (k, v) in enumerate([("Lab", lab), ("Status", status), ("Date", date), ("Region", region)]):
            x = 1120 + i * 125
            self.text(f"mk{i}", x, 24, 120, 18, k.upper(), size=9.5, color=MUTE)
            self.text(f"mv{i}", x, 42, 120, 22, f"<b>{v}</b>", size=12.5)
        self.box("rule", 30, 92, W - 60, 1, "", f"rounded=0;fillColor={LINE};strokeColor=none;")

    # ------------------------------------------------------------ primitives
    def box(self, id, x, y, w, h, val, style):
        self.cells.append(f'<mxCell id="{id}" value="{_e(val)}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')

    def icon(self, id, x, y, s, img):
        self.box(id, x, y, s, s, "", f"image;aspect=fixed;labelBackgroundColor=none;html=1;points=[];image=img/lib/azure2/{img};")

    def text(self, id, x, y, w, h, val, size=12, align="left", color=INK, valign="top"):
        self.box(id, x, y, w, h, val, f"text;html=1;whiteSpace=wrap;align={align};verticalAlign={valign};fontSize={size};fontColor={color};{F}")

    # ------------------------------------------------------------ building blocks
    def scope(self, id, x, y, w, h, label, kind):
        stroke, fill, dashed, bold, size, img = SCOPES[kind]
        self.box(id, x, y, w, h, label,
                 f"rounded=0;whiteSpace=wrap;html=1;{'dashed=1;dashPattern=6 4;' if dashed else ''}fillColor={fill};strokeColor={stroke};strokeWidth=1.3;"
                 f"verticalAlign=top;align=left;spacingLeft={40 if img else 12};spacingTop=8;fontSize={size};fontStyle={1 if bold else 0};fontColor={SUB};{F}")
        if img:
            self.icon(id + "-i", x + 10, y + 7, 22, img)

    def tile(self, id, cx, y, img, name, detail="", s=52, tw=190):
        """Icon with name and detail centred underneath."""
        self.icon(id, cx - s / 2, y, s, img)
        body = f'<b>{name}</b>' + (f'<br><font color="{SUB}">{detail}</font>' if detail else "")
        self.text(id + "-t", cx - tw / 2, y + s + 4, tw, 80, body, size=11.5, align="center")

    def side(self, id, x, y, img, name, detail="", s=48, tw=260):
        """Icon with name and detail to its right."""
        self.icon(id, x, y, s, img)
        body = f'<b>{name}</b>' + (f'<br><font color="{SUB}">{detail}</font>' if detail else "")
        self.text(id + "-t", x + s + 12, y - 2, tw, 120, body, size=11.5)

    def card(self, id, x, y, w, h, title, body="", accent=AZURE, fill="#FFFFFF", img=None):
        """A white card with a coloured left bar: for things without a resource icon (rules, roles, groups)."""
        self.box(id, x, y, w, h, "", f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={LINE};strokeWidth=1;")
        self.box(id + "-bar", x, y, 4, h, "", f"rounded=0;fillColor={accent};strokeColor=none;")
        pad = 16
        if img:
            self.icon(id + "-i", x + 14, y + 12, 30, img)
            pad = 54
        html = f'<b>{title}</b>' + (f'<br><font color="{SUB}">{body}</font>' if body else "")
        self.text(id + "-t", x + pad, y + 8, w - pad - 10, h - 12, html, size=11.5)

    def edge(self, id, src, tgt, kind="traffic", extra="", pts=(), label=""):
        color, dashed, width = LINES[kind]
        arr = ('<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}" />' for x, y in pts) + "</Array>") if pts else ""
        lab = (f"fontSize=10.5;fontColor={color};labelBackgroundColor=#FFFFFF;{F}") if label else ""
        self.cells.append(f'<mxCell id="{id}" value="{_e(label)}" style="endArrow=block;endFill=1;html=1;rounded=0;edgeStyle=orthogonalEdgeStyle;strokeColor={color};strokeWidth={width};'
                          f'{"dashed=1;dashPattern=5 4;" if dashed else ""}{lab}{extra}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')

    def num(self, id, x, y, n, color=NAVY):
        self.box(id, x, y, 24, 24, str(n), f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor={color};strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontStyle=1;fontSize=12;{F}")

    def cross(self, id, x, y):
        self.box(id, x, y, 22, 22, "✕", f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor={BAD};strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontStyle=1;fontSize=12;{F}")

    # ------------------------------------------------------------ right-hand panels
    PANEL = (f"rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor={LINE};strokeWidth=1;align=left;verticalAlign=top;"
             f"spacingLeft=14;spacingTop=10;spacingRight=10;fontSize=11.5;fontColor={INK};{F}")

    def flow_panel(self, items, y=120, h=330, title="How it works"):
        """items: (number, colour, html text)."""
        rows = "".join(
            f'<tr><td style="vertical-align:top;padding:4px 8px 6px 0"><span style="display:inline-block;width:20px;height:20px;border-radius:10px;background:{c};color:#fff;text-align:center;font-weight:bold;line-height:20px">{n}</span></td>'
            f'<td style="vertical-align:top;padding:4px 0 6px 0">{t}</td></tr>' for n, c, t in items)
        self.box("p-flow", PX, y, PW, h, f'<b style="font-size:13px">{title}</b><br><table style="margin-top:6px;font-size:11.5px">{rows}</table>', self.PANEL)

    def kv_panel(self, rows, y=465, h=215, title="Configuration", id="p-cfg"):
        r = "".join(f'<tr><td style="color:{SUB};padding:2px 10px 3px 0;vertical-align:top;white-space:nowrap">{k}</td><td style="padding:2px 0 3px 0">{v}</td></tr>' for k, v in rows)
        self.box(id, PX, y, PW, h, f'<b style="font-size:13px">{title}</b><table style="margin-top:6px;font-size:11px">{r}</table>', self.PANEL)

    def results_panel(self, rows, title, y=695, h=165):
        """rows: (label, text, good). good=True ✓ green, False ✕ red."""
        r = "".join(f'<tr><td style="color:{OK if g else BAD};padding:2px 10px 3px 0;white-space:nowrap;vertical-align:top"><b>{"✓" if g else "✕"} {k}</b></td><td style="padding:2px 0 3px 0">{v}</td></tr>' for k, v, g in rows)
        style = self.PANEL.replace(f"fillColor=#FFFFFF;strokeColor={LINE}", f"fillColor={OK_SOFT};strokeColor={OK}")
        self.box("p-res", PX, y, PW, h, f'<b style="font-size:13px">{title}</b><table style="margin-top:6px;font-size:11px">{r}</table>', style)

    def plan_panel(self, lines, title="Test plan", y=695, h=165):
        """The plan-version stand-in for results_panel: numbered questions, no answers."""
        r = "".join(f'<tr><td style="color:{WARN};padding:2px 8px 3px 0;vertical-align:top"><b>{i}.</b></td><td style="padding:2px 0 3px 0">{t}</td></tr>' for i, t in enumerate(lines, 1))
        style = self.PANEL.replace(f"fillColor=#FFFFFF;strokeColor={LINE}", f"fillColor={WARN_SOFT};strokeColor={WARN}")
        self.box("p-res", PX, y, PW, h, f'<b style="font-size:13px">{title}</b><table style="margin-top:6px;font-size:11px">{r}</table>', style)

    def line_key(self, kinds):
        """kinds: (line kind, label) for the key under the right column."""
        x = PX
        for i, (k, label) in enumerate(kinds):
            color, dashed, _ = LINES[k]
            self.box(f"lk{i}", x, 875, 30, 1, "", f"rounded=0;fillColor=none;strokeColor={color};strokeWidth=2;{'dashed=1;' if dashed else ''}")
            self.text(f"lkt{i}", x + 36, 866, 120, 20, label, size=10.5, color=SUB)
            x += 36 + 8 + 6.2 * len(label) + 14

    def save(self, out, script, note="All cost-bearing resources deleted after the lab"):
        self.text("foot", 30, 912, 1200, 20, f"Generated by {script} · Microsoft Azure architecture icons · {note}", size=10, color=MUTE)
        xml = (f'<mxfile host="app.diagrams.net">\n  <diagram name="Architecture" id="arch">\n    <mxGraphModel dx="{W}" dy="{H}" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" background="#FFFFFF" math="0" shadow="0">\n      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n        '
               + "\n        ".join(self.cells) + '\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n')
        open(out, "w", encoding="utf-8").write(xml)
        print("wrote", out)
