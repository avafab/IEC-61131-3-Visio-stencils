"""Builds the IEC 61131-3 Excel library (SFC and Ladder): IEC61131-3_Excel.xlsx.

Usage:  python3 build_excel.py <output_file.xlsx>
Needs: XlsxWriter. All shapes are native Excel shapes (no macros, no pictures)."""
import re
import sys
import zipfile

import xlsxwriter

import xl_shapes as X
from xl_shapes import Group, Conn

OUT = sys.argv[1] if len(sys.argv) > 1 else "IEC61131-3_Excel.xlsx"
CELL = 20  # grid: square cells, 20 px


# ------------------------------------------------------------- palette
class Palette:
    """Puts the items in rows; each item has a title and a group of shapes."""

    def __init__(self, top=3, left=1, maxw=1180):
        self.nodes, self.labels = [], []
        self.x, self.y, self.rowh, self.left, self.maxw = left * CELL, top * CELL, 0, left * CELL, maxw

    def section(self, title):
        self.newline()
        self.nodes.append(X.text(self.left - 4, self.y, 900, 20, title, size=10, bold=True, color="1F4E79"))
        self.y += 2 * CELL

    def newline(self):
        if self.rowh:
            self.y += self.rowh + 2 * CELL
        self.x, self.rowh = self.left, 0

    def item(self, title, build, w, h):
        w_cells = -(-w // CELL) + 1
        if self.x + w > self.maxw and self.x > self.left:
            self.newline()
        self.nodes.append(X.text(self.x - 4, self.y - 2, max(w + 8, 160), 18, title, size=8, italic=True,
                                 color="595959", anchor="t"))
        g = Group(title)
        build(g, self.x, self.y + CELL)
        self.nodes.append(g if len(g.items) > 1 else g.items[0])
        self.x += w_cells * CELL + CELL
        self.rowh = max(self.rowh, h + CELL)


def single(f):
    return lambda g, x, y: g.add(f(x, y))


# ------------------------------------------------------------ SFC items
def sfc_palette():
    p = Palette()
    p.section("BASIC ELEMENTS – copy a shape (Ctrl+C) and paste it into your sheet (Ctrl+V)")
    p.item("Step", single(lambda x, y: X.step(x, y, "1")), 40, 40)
    p.item("Initial step", single(lambda x, y: X.step(x, y, "0", "init")), 40, 40)
    p.item("Macro step", single(lambda x, y: X.step(x, y, "M1", "macro")), 40, 40)
    p.item("Final step", single(lambda x, y: X.step(x, y, "9", "final")), 40, 40)
    p.item("Transition", single(lambda x, y: X.transition(x, y, "T1", 120)), 120, 20)
    p.item("Action with qualifier", lambda g, x, y: g.add(X.action(x, y)[0]), 140, 40)
    p.item("Simple action", single(lambda x, y: X.action_box(x, y)), 140, 40)
    p.item("OR line (selection)", single(lambda x, y: X.or_line(x, y + 5, 240)), 240, 10)
    p.item("AND double line (parallel)", single(lambda x, y: X.and_line(x, y, 240)), 240, 6)
    p.item("Comment", single(lambda x, y: X.text(x, y, 160, 40, "Comment", italic=True, border=True)), 160, 40)

    def jmp(g, x, y):
        t = g.add(X.transition(x, y, "T5", 120))
        X.jump(g, t, "1")
    p.item("Jump to a step", jmp, 120, 60)

    p.section("READY-MADE BLOCKS – the shapes are already connected")
    p.item("Step + transition", lambda g, x, y: X.sfc_step(g, x, y, "1", trans="T1"), 200, 80)
    p.item("Step + action + transition", lambda g, x, y: X.sfc_step(g, x, y, "1", act=X.ACT, trans="T1"), 200, 80)
    p.item("Initial step + action + transition",
           lambda g, x, y: X.sfc_step(g, x, y, "0", "init", act=X.ACT, trans="T0"), 200, 80)
    p.item("Macro step + transition", lambda g, x, y: X.sfc_step(g, x, y, "M1", "macro", trans="T1"), 200, 80)

    def seq(g, x, y):
        a = X.sfc_step(g, x, y, "1", act=X.ACT, trans="T1")
        b = X.sfc_step(g, x, y + 100, "2", act=X.ACT, trans="T2")
        g.add(Conn(a["trans"], 1, b["step"], 0))
    p.item("Sequence of two steps", seq, 200, 180)
    p.item("OR divergence, 2 branches (selection)", lambda g, x, y: X.or_divergence(g, 2, x, y), 440, 200)
    p.item("OR convergence, 2 branches", lambda g, x, y: X.or_convergence(g, 2, x, y), 440, 200)
    p.item("OR divergence, 3 branches", lambda g, x, y: X.or_divergence(g, 3, x, y), 680, 200)
    p.item("OR convergence, 3 branches", lambda g, x, y: X.or_convergence(g, 3, x, y), 680, 200)
    p.item("AND divergence, 2 branches (parallel)", lambda g, x, y: X.and_divergence(g, 2, x, y), 440, 206)
    p.item("AND convergence, 2 branches (synchronization)", lambda g, x, y: X.and_convergence(g, 2, x, y), 440, 206)
    p.item("AND divergence, 3 branches", lambda g, x, y: X.and_divergence(g, 3, x, y), 680, 206)
    p.item("AND convergence, 3 branches", lambda g, x, y: X.and_convergence(g, 3, x, y), 680, 206)
    p.newline()
    return p


# ---------------------------------------------------------- Ladder items
def r_simple(g, x, y):
    a = g.add(X.contact(x + 20, y, "NO", "Input"))
    c = g.add(X.coil(x + 300, y, "", "Output"))
    g.add(X.wire(a, 1, c, 0))


def r_series(g, x, y):
    a = g.add(X.contact(x + 20, y, "NO", "Input_1"))
    b = g.add(X.contact(x + 120, y, "NO", "Input_2"))
    c = g.add(X.coil(x + 300, y, "", "Output"))
    g.add(X.wire(a, 1, b, 0), X.wire(b, 1, c, 0))


def _par(g, x, y, top, bot, nxt):
    j1 = g.add(X.node(x + 10, y + 40))
    a = g.add(X.contact(x + 40, y, top[0], top[1]))
    b = g.add(X.contact(x + 40, y + 60, bot[0], bot[1]))
    j2 = g.add(X.node(x + 130, y + 40))
    g.add(X.wire(j1, 0, a, 0), X.wire(a, 1, j2, 0))
    X.branch(g, j1, 0, b, 0, True)
    X.branch(g, b, 1, j2, 0, False)
    return j2


def r_parallel(g, x, y):
    j2 = _par(g, x, y, ("NO", "Input_1"), ("NO", "Input_2"), None)
    c = g.add(X.coil(x + 300, y, "", "Output"))
    g.add(X.wire(j2, 0, c, 0))


def r_selfhold(g, x, y):
    j2 = _par(g, x, y, ("NO", "Start"), ("NO", "K1"), None)
    s = g.add(X.contact(x + 160, y, "NC", "Stop"))
    c = g.add(X.coil(x + 300, y, "", "K1"))
    g.add(X.wire(j2, 0, s, 0), X.wire(s, 1, c, 0))


def r_rails(g, x, y):
    l = g.add(X.rail(x, y, 200))
    r = g.add(X.rail(x + 400, y, 200))
    a = g.add(X.contact(x + 60, y + 0, "NO", "Input"))
    c = g.add(X.coil(x + 280, y + 0, "", "Output"))
    g.add(X.wire(l, 4, a, 0), X.wire(a, 1, c, 0), X.wire(c, 1, r, 4))


FBS = [("TON", ("IN", "PT"), ("Q", "ET")), ("TOF", ("IN", "PT"), ("Q", "ET")), ("TP", ("IN", "PT"), ("Q", "ET")),
       ("CTU", ("CU", "R", "PV"), ("Q", "CV")), ("CTD", ("CD", "LD", "PV"), ("Q", "CV")),
       ("R_TRIG", ("CLK",), ("Q",)), ("F_TRIG", ("CLK",), ("Q",)), ("SR", ("S1", "R"), ("Q1",)),
       ("RS", ("S", "R1"), ("Q1",))]


def ladder_palette():
    p = Palette()
    p.section("CONTACTS AND COILS – copy a shape (Ctrl+C) and paste it into your sheet (Ctrl+V)")
    for k, t in (("NO", "NO contact"), ("NC", "NC contact"), ("P", "P contact (rising edge)"),
                 ("N", "N contact (falling edge)")):
        p.item(t, single(lambda x, y, k=k: X.contact(x, y, k)), 100, 60)
    for k, t in (("", "Coil"), ("/", "Negated coil"), ("S", "Set coil"), ("R", "Reset coil")):
        p.item(t, single(lambda x, y, k=k: X.coil(x, y, k)), 100, 60)
    p.item("Node", single(lambda x, y: X.node(x + 3, y + 3)), 20, 6)
    p.item("Power rail", single(lambda x, y: X.rail(x, y, 200)), 20, 200)
    p.section("FUNCTION BLOCKS")
    p.item("Generic block", lambda g, x, y: g.add(X.fb(x, y)[0]), 140, 120)
    for typ, ins, outs in FBS:
        rows = max(len(ins), len(outs))
        p.item(typ + " block", lambda g, x, y, t=typ, i=ins, o=outs: g.add(X.fb(x, y, t[0] + "1", t, i, o)[0]),
               140, 60 + rows * 20)
    p.section("READY-MADE RUNGS – the shapes are already connected")
    p.item("Contact + coil", r_simple, 360, 60)
    p.item("Contacts in series (AND)", r_series, 360, 60)
    p.item("Contacts in parallel (OR)", r_parallel, 360, 120)
    p.item("Start/stop self-holding", r_selfhold, 360, 120)
    p.item("Rung with power rails", r_rails, 406, 200)
    p.newline()
    return p


# ------------------------------------------------------- mixing plant example
def example_mix():
    nodes, g = [], Group("Mixing plant SFC")
    nodes.append(X.text(40, 60, 700, 30, "Mixing plant – SFC", size=14, bold=True))
    XC = 320
    s0 = X.sfc_step(g, XC - 20, 120, "0", "init", act=("N", "READY_LAMP"), trans="START AND LEVEL_MIN")
    s1 = X.sfc_step(g, XC - 20, 220, "1", act=("N", "FILL_VALVE"), trans="LEVEL_MAX")
    g.add(Conn(s0["trans"], 1, s1["step"], 0))
    L, R = 160, 480
    b1, f1 = X.bar(g, "and", [L, XC, R], 320)
    g.add(Conn(s1["trans"], 1, b1, X.bar_site(b1, f1[XC])))
    waits = []
    for c, n, act, tr, w in ((L, "2", ("N", "MIXER_MOTOR"), "Step2.T >= T#30s", "4"),
                             (R, "3", ("N", "HEATER"), "TEMP >= 60.0", "5")):
        a = X.sfc_step(g, c - 20, 346, n, act=act, trans=tr)
        g.add(Conn(b1, X.bar_site(b1, f1[c], True), a["step"], 0))
        b = X.sfc_step(g, c - 20, 446, w)
        g.add(Conn(a["trans"], 1, b["step"], 0))
        waits.append((c, b["step"]))
    b2, f2 = X.bar(g, "and", [L, XC, R], 506)
    for c, sid in waits:
        g.add(Conn(sid, 2, b2, X.bar_site(b2, f2[c])))
    t4 = g.add(X.transition(XC - 20, 532, "TRUE"))
    g.add(Conn(b2, X.bar_site(b2, f2[XC], True), t4, 0))
    s6 = X.sfc_step(g, XC - 20, 572, "6", act=("N", "DRAIN_VALVE"))
    g.add(Conn(t4, 1, s6["step"], 0))
    L2, R2 = 140, 500
    b3, f3 = X.bar(g, "or", [L2, XC, R2], 632)
    g.add(Conn(s6["step"], 2, b3, X.bar_site(b3, f3[XC])))
    for c, tr, dest in ((L2, "LEVEL_MIN AND AUTO_MODE", "1"), (R2, "LEVEL_MIN AND NOT AUTO_MODE", "0")):
        t = g.add(X.transition(c - 20, 652, tr, 220))
        g.add(Conn(b3, X.bar_site(b3, f3[c]), t, 0))
        X.jump(g, t, dest)
    nodes.append(g)
    nodes.append(X.text(40, 760, 700, 110, [
        ("How it works", True),
        "0 – Plant ready. START with an empty tank starts the cycle.",
        "1 – Fill the tank with water up to LEVEL_MAX.",
        "2 and 3 – In parallel: mix for 30 s and heat up to 60 °C.",
        "4 and 5 – Wait: the cycle continues only when both branches are complete.",
        "6 – Drain down to LEVEL_MIN. With AUTO_MODE go back to step 1, otherwise go back to step 0."],
        size=9, anchor="t", border=True, wrap=True))
    return nodes


def example_ladder():
    nodes, g = [], Group("Ladder example")
    nodes.append(X.text(40, 60, 700, 30, "Ladder example – start, stop and function block", size=14, bold=True))
    l = g.add(X.rail(60, 120, 460))
    r = g.add(X.rail(740, 120, 460))
    # rung 1: wire at y = 160
    a = g.add(X.contact(100, 120, "NO", "START_BUTTON"))
    b = g.add(X.contact(200, 120, "NO", "MACHINE_READY"))
    c = g.add(X.coil(640, 120, "S", "CYCLE_ON"))
    g.add(X.wire(l, 4, a, 0), X.wire(a, 1, b, 0), X.wire(b, 1, c, 0), X.wire(c, 1, r, 4))
    # rung 2: wire at y = 260
    j1 = g.add(X.node(80, 260))
    d = g.add(X.contact(100, 220, "NO", "STOP_BUTTON"))
    f_ = g.add(X.contact(100, 280, "NC", "MACHINE_READY"))
    j2 = g.add(X.node(190, 260))
    c2 = g.add(X.coil(640, 220, "R", "CYCLE_ON"))
    g.add(X.wire(l, 14, j1, 0), X.wire(j1, 0, d, 0), X.wire(d, 1, j2, 0), X.wire(j2, 0, c2, 0), X.wire(c2, 1, r, 14))
    X.branch(g, j1, 0, f_, 0, True)
    X.branch(g, f_, 1, j2, 0, False)
    # rung 3: TON block, IN wire at y = 460
    e1 = g.add(X.contact(100, 420, "NO", "CYCLE_ON"))
    fbg, body, pins = X.fb(380, 400, "Timer1", "TON", ("IN", "PT"), ("Q", "ET"))
    g.add(fbg)
    q = g.add(X.coil(640, 420, "", "ALARM_LAMP"))
    pt = g.add(X.text(300, 470, 80, 20, "T#10s", size=8, align="r"))
    g.add(X.wire(l, 34, e1, 0), X.wire(e1, 1, body, pins["IN"]), X.wire(body, pins["Q"], q, 0),
          X.wire(q, 1, r, 34))
    nodes.append(g)
    return nodes


# ----------------------------------------------------------- Excel workbook
def build():
    wb = xlsxwriter.Workbook(OUT)
    wb.set_properties({"title": "IEC 61131-3 – Excel library for SFC and Ladder", "author": "Fabrizio Avantaggiato",
                       "comments": "CC BY-SA 4.0"})
    f_title = wb.add_format({"bold": True, "font_size": 14, "font_name": "Arial"})
    f_sec = wb.add_format({"bold": True, "font_size": 10, "font_name": "Arial", "font_color": "#1F4E79"})
    f_lbl = wb.add_format({"font_size": 8, "font_name": "Arial", "font_color": "#595959", "italic": True})
    f_txt = wb.add_format({"font_size": 11, "font_name": "Arial", "text_wrap": True, "valign": "top"})
    f_h = wb.add_format({"bold": True, "font_size": 12, "font_name": "Arial", "font_color": "#1F4E79"})
    f_lic = wb.add_format({"font_size": 9, "font_name": "Arial", "font_color": "#FFFFFF", "bg_color": "#00B050",
                           "text_wrap": True, "valign": "vcenter"})

    def grid_sheet(name, title, shapes=True):
        ws = wb.add_worksheet(name)
        ws.set_column(0, 200, 2.14)  # 20 px
        ws.set_default_row(15)  # 20 px
        ws.hide_gridlines(1)
        ws.set_paper(9)  # A4
        ws.fit_to_pages(1, 0)
        ws.write(0, 1, title, f_title)
        if shapes:
            ws.insert_textbox(0, 0, "x")  # placeholder: creates the drawing part, replaced later
        return ws

    # Read me
    ws = wb.add_worksheet("Read me")
    ws.set_column(0, 0, 3)
    ws.set_column(1, 1, 110)
    ws.set_paper(9)
    ws.set_landscape()
    ws.fit_to_pages(1, 0)
    rows = [
        ("IEC 61131-3 – Excel library for SFC and Ladder", f_title),
        ("Draw SFC (GRAFCET) and Ladder diagrams on paper before you write the PLC program.", f_txt),
        ("", None),
        ("How to use it", f_h),
        ("1. Open the «SFC» or «LADDER» sheet. The name of each shape is above it.", f_txt),
        ("2. Click the border of a shape. Copy it with Ctrl+C (Mac: Cmd+C).", f_txt),
        ("3. Go to the «Drawing» sheet or to your own Excel file. Paste with Ctrl+V (Mac: Cmd+V).", f_txt),
        ("4. To change the text, click the shape and type. In ready-made blocks, double-click the text.", f_txt),
        ("5. To connect two shapes: Insert > Shapes > Lines > Elbow Connector. "
         "Move the mouse near a shape to see its connection points. Drag from one point to the other.", f_txt),
        ("6. When you move a shape, the connected connectors move with it.", f_txt),
        ("7. To align shapes to the grid, hold Alt (Windows) while you drag. "
         "The cells are square (20 × 20 pixels), like graph paper.", f_txt),
        ("", None),
        ("Tips", f_h),
        ("• Ready-made blocks are groups. To move one shape only, click twice (first the group, then the shape).", f_txt),
        ("• To split a ready-made block: right-click > Group > Ungroup.", f_txt),
        ("• To remove the arrow from a connector: right-click > Format Shape > Line > End Arrow type > none.", f_txt),
        ("• The «Drawing» sheet is ready to print on A4 paper.", f_txt),
        ("• Write variable names and code in English, so that everyone can read them.", f_txt),
        ("", None),
        ("Sheets", f_h),
        ("SFC – steps, transitions, actions, OR and AND lines, ready-made blocks.", f_txt),
        ("LADDER – contacts, coils, power rails, nodes, function blocks (TON, TOF, TP, CTU, CTD, R_TRIG, F_TRIG, SR, RS), ready-made rungs.", f_txt),
        ("SFC example – mixing plant. LADDER example – start, stop and timer.", f_txt),
        ("Drawing – empty graph-paper sheet for your diagram.", f_txt),
        ("", None),
        ("The same shapes are also available for draw.io and Visio: https://github.com/avafab/IEC-61131-3-Visio-stencils", f_txt),
        ("", None),
        ("IEC 61131-3 stencils pack by Fabrizio Avantaggiato is licensed under a Creative Commons "
         "Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0).", f_lic),
    ]
    for i, (t, f) in enumerate(rows):
        if t:
            ws.write(i + 1, 1, t, f)
    ws.set_row(len(rows), 30)
    ws.activate()

    sheets = []
    for name, title, nodes_fn in (("SFC", "SFC library (IEC 61131-3 / GRAFCET)", sfc_palette),
                                  ("LADDER", "Ladder library (IEC 61131-3)", ladder_palette)):
        ws = grid_sheet(name, title)
        p = nodes_fn()
        sheets.append(p.nodes)
    ws = grid_sheet("SFC example", "")
    sheets.append(example_mix())
    ws = grid_sheet("LADDER example", "")
    sheets.append(example_ladder())
    ws = grid_sheet("Drawing", "My diagram", shapes=False)
    ws.write(1, 1, "Paste the shapes from the SFC and LADDER sheets here.", f_lbl)
    wb.close()

    # replace the drawing parts with the real shapes
    zin = zipfile.ZipFile(OUT)
    files = {n: zin.read(n) for n in zin.namelist()}
    zin.close()
    order = sorted([n for n in files if re.match(r"xl/drawings/drawing\d+\.xml$", n)],
                   key=lambda n: int(re.findall(r"\d+", n)[0]))
    assert len(order) == len(sheets), (order, len(sheets))
    for name, nodes in zip(order, sheets):
        files[name] = X.drawing(nodes).encode("utf-8")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in files.items():
            z.writestr(n, d)
    print(OUT)


if __name__ == "__main__":
    build()
