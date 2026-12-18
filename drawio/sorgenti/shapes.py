"""Forme IEC 61131-3 (SFC/GRAFCET e Ladder) per draw.io."""
from html import escape as hesc
from drawio_build import Model, stencil, pts

# ---------------------------------------------------------------- stencil SFC
TRANSITION = stencil("""
<shape name="Transizione" w="40" h="20" aspect="variable" strokewidth="inherit">
 <foreground>
  <path><move x="20" y="0"/><line x="20" y="20"/></path><stroke/>
  <strokewidth width="3"/>
  <path><move x="8" y="10"/><line x="32" y="10"/></path><stroke/>
 </foreground>
</shape>""")

MACRO = stencil("""
<shape name="Macro-passo" w="40" h="40" aspect="variable" strokewidth="inherit">
 <foreground>
  <rect x="0" y="0" w="40" h="40"/><fillstroke/>
  <path><move x="0" y="5"/><line x="40" y="5"/></path><stroke/>
  <path><move x="0" y="35"/><line x="40" y="35"/></path><stroke/>
 </foreground>
</shape>""")

# ------------------------------------------------------------- stencil Ladder
def _contact(name, extra=""):
    return stencil("""
<shape name="%s" w="60" h="40" aspect="variable" strokewidth="inherit">
 <foreground>
  <path><move x="0" y="20"/><line x="24" y="20"/></path><stroke/>
  <path><move x="24" y="8"/><line x="24" y="32"/></path><stroke/>
  <path><move x="36" y="8"/><line x="36" y="32"/></path><stroke/>
  <path><move x="36" y="20"/><line x="60" y="20"/></path><stroke/>
  %s
 </foreground>
</shape>""" % (name, extra))


def _letter(ch):
    return '<fontsize size="11"/><text str="%s" x="30" y="20" align="center" valign="middle"/>' % ch


def _coil(name, extra=""):
    return stencil("""
<shape name="%s" w="60" h="40" aspect="variable" strokewidth="inherit">
 <foreground>
  <path><move x="0" y="20"/><line x="21.5" y="20"/></path><stroke/>
  <path><move x="26" y="8"/><curve x1="20" y1="14" x2="20" y2="26" x3="26" y3="32"/></path><stroke/>
  <path><move x="34" y="8"/><curve x1="40" y1="14" x2="40" y2="26" x3="34" y3="32"/></path><stroke/>
  <path><move x="38.5" y="20"/><line x="60" y="20"/></path><stroke/>
  %s
 </foreground>
</shape>""" % (name, extra))


NO = _contact("Contatto NA")
NC = _contact("Contatto NC", '<path><move x="25" y="31"/><line x="35" y="9"/></path><stroke/>')
POS = _contact("Contatto P", _letter("P"))
NEG = _contact("Contatto N", _letter("N"))
COIL = _coil("Bobina")
COIL_N = _coil("Bobina negata", '<path><move x="26" y="30"/><line x="34" y="10"/></path><stroke/>')
COIL_S = _coil("Bobina Set", _letter("S"))
COIL_R = _coil("Bobina Reset", _letter("R"))

RAIL = stencil("""
<shape name="Barra" w="6" h="200" aspect="variable" strokewidth="inherit">
 <foreground><strokewidth width="2"/><path><move x="3" y="0"/><line x="3" y="200"/></path><stroke/></foreground>
</shape>""")

PIN_IN = stencil("""
<shape name="Pin ingresso" w="60" h="20" aspect="variable" strokewidth="inherit">
 <foreground><path><move x="0" y="10"/><line x="20" y="10"/></path><stroke/></foreground>
</shape>""")

PIN_OUT = stencil("""
<shape name="Pin uscita" w="60" h="20" aspect="variable" strokewidth="inherit">
 <foreground><path><move x="40" y="10"/><line x="60" y="10"/></path><stroke/></foreground>
</shape>""")

# ------------------------------------------------------------------- stili
FONT = "html=1;whiteSpace=wrap;fontFamily=Helvetica;"
INV = "fillColor=none;"  # stencil senza riempimento
STEP_PTS = pts([(0.5, 0), (0.5, 1), (1, 0.5), (0, 0.5)])

S_STEP = "rounded=0;" + FONT + "fontSize=14;" + STEP_PTS
S_INIT = "shape=ext;double=1;margin=4;rounded=0;" + FONT + "fontSize=14;" + STEP_PTS
S_FINAL = S_STEP + "strokeWidth=3;"
S_MACRO = MACRO + FONT + "fontSize=14;pointerEvents=1;" + STEP_PTS
S_TRANS = (TRANSITION + INV + FONT + "pointerEvents=1;labelPosition=right;verticalLabelPosition=middle;"
           "align=left;verticalAlign=middle;spacingLeft=2;whiteSpace=nowrap;fontSize=12;"
           + pts([(0.5, 0), (0.5, 1)]))
S_ACTQ = "rounded=0;" + FONT + "fontSize=12;" + pts([(0, 0.5)])
S_ACTN = "rounded=0;" + FONT + "fontSize=12;align=left;spacingLeft=6;"
S_ACTION = "rounded=0;" + FONT + "fontSize=12;align=left;spacingLeft=6;" + pts([(0, 0.5)])
S_LINK = "endArrow=none;html=1;rounded=0;edgeStyle=orthogonalEdgeStyle;"
S_LINK_ARROW = "endArrow=block;endFill=1;html=1;rounded=0;edgeStyle=orthogonalEdgeStyle;"
S_COMMENT = "text;" + FONT + "fontSize=11;align=left;verticalAlign=top;fontStyle=2;"


def or_line_style(fracs):
    return "shape=line;html=1;strokeWidth=1;pointerEvents=1;" + pts([(f, 0.5) for f in fracs])


def and_line_style(fracs):
    return ("shape=partialRectangle;top=1;bottom=1;left=0;right=0;fillColor=none;html=1;pointerEvents=1;"
            + pts([(f, 0) for f in fracs] + [(f, 1) for f in fracs]))


EVEN = [i / 10 for i in range(11)]

S_LBL_TOP = "verticalLabelPosition=top;verticalAlign=bottom;labelPosition=center;align=center;spacingBottom=-4;fontSize=11;"
S_CONTACT = INV + FONT + "pointerEvents=1;whiteSpace=nowrap;" + S_LBL_TOP + pts([(0, 0.5), (1, 0.5)])
S_WIRE = "endArrow=none;html=1;rounded=0;edgeStyle=orthogonalEdgeStyle;"
S_RAIL = RAIL + INV + FONT + "pointerEvents=1;" + pts([(0.5, i / 20) for i in range(21)])
S_NODE = ("shape=waypoint;sketch=0;size=6;pointerEvents=1;fillColor=default;resizable=0;rotatable=0;"
          "perimeter=centerPerimeter;snapToPoint=1;" + pts([(0.5, 0.5)]))
S_FB_BOX = "rounded=0;" + FONT + "fontSize=12;fontStyle=1;verticalAlign=top;spacingTop=2;"
S_FB_INST = "text;" + FONT + "fontSize=11;align=center;verticalAlign=bottom;"
S_PIN_IN = PIN_IN + INV + FONT + "pointerEvents=1;align=left;spacingLeft=22;fontSize=10;whiteSpace=nowrap;" + pts([(0, 0.5)])
S_PIN_OUT = PIN_OUT + INV + FONT + "pointerEvents=1;align=right;spacingRight=22;fontSize=10;whiteSpace=nowrap;" + pts([(1, 0.5)])

BOT, TOP, RIGHT, LEFT, MID = (0.5, 1), (0.5, 0), (1, 0.5), (0, 0.5), (0.5, 0.5)


# --------------------------------------------------------------- costruttori SFC
def action(m, x, y, q="N", name="Action"):
    g = m.group(x, y, 140, 40)
    qid = m.vertex(S_ACTQ, 0, 0, 30, 40, q, parent=g)
    m.vertex(S_ACTN, 30, 0, 110, 40, name, parent=g)
    return qid


def step(m, x, y, label="1", kind="step", act=None, trans=None):
    """Passo in (x, y). act = (qualificatore, nome) o stringa; trans = etichetta.
    Restituisce dict con id del passo, della transizione e y del fondo."""
    style = {"step": S_STEP, "init": S_INIT, "final": S_FINAL, "macro": S_MACRO}[kind]
    sid = m.vertex(style, x, y, 40, 40, label)
    out = {"step": sid, "trans": None, "bottom": y + 40}
    if act:
        if isinstance(act, tuple):
            aid = action(m, x + 60, y, *act)
        else:
            aid = m.vertex(S_ACTION, x + 60, y, 140, 40, act)
        m.edge(sid, aid, S_LINK, exit=RIGHT, entry=LEFT)
    if trans:
        tid = m.vertex(S_TRANS, x, y + 60, 40, 20, trans)
        m.edge(sid, tid, S_LINK, exit=BOT, entry=TOP)
        out["trans"] = tid
        out["bottom"] = y + 80
    return out


def bar(m, kind, centers, y, pad=10):
    x0 = min(centers) - pad
    w = max(centers) - min(centers) + 2 * pad
    fr = [(c - x0) / w for c in centers]
    if kind == "or":
        bid = m.vertex(or_line_style(fr), x0, y - 5, w, 10)
    else:
        bid = m.vertex(and_line_style(fr), x0, y, w, 6)
    return bid, {c: f for c, f in zip(centers, fr)}


PITCH = 240
ACT = ("N", "Action")


def or_divergence(m, n, x=0, y=0, first=1):
    cols = [x + i * PITCH + 20 for i in range(n)]
    cx = cols[n // 2] if n % 2 else (cols[0] + cols[-1]) / 2
    top = step(m, cx - 20, y, str(first), act=ACT)
    yl = y + 60
    bid, fr = bar(m, "or", cols + ([cx] if cx not in cols else []), yl)
    m.edge(top["step"], bid, S_LINK, exit=BOT, entry=(fr[cx], 0.5))
    for i, c in enumerate(cols):
        tid = m.vertex(S_TRANS, c - 20, yl + 20, 40, 20, "T%d" % (first + i))
        m.edge(bid, tid, S_LINK, exit=(fr[c], 0.5), entry=TOP)
        s = step(m, c - 20, yl + 60, str(first + 1 + i), act=ACT, trans="T%d" % (first + n + i))
        m.edge(tid, s["step"], S_LINK, exit=BOT, entry=TOP)


def or_convergence(m, n, x=0, y=0, first=1):
    cols = [x + i * PITCH + 20 for i in range(n)]
    cx = cols[n // 2] if n % 2 else (cols[0] + cols[-1]) / 2
    yl = y + 100
    bid, fr = bar(m, "or", cols + ([cx] if cx not in cols else []), yl)
    for i, c in enumerate(cols):
        s = step(m, c - 20, y, str(first + i), act=ACT, trans="T%d" % (first + i))
        m.edge(s["trans"], bid, S_LINK, exit=BOT, entry=(fr[c], 0.5))
    b = step(m, cx - 20, yl + 20, str(first + n), act=ACT, trans="T%d" % (first + n))
    m.edge(bid, b["step"], S_LINK, exit=(fr[cx], 0.5), entry=TOP)


def and_divergence(m, n, x=0, y=0, first=1):
    cols = [x + i * PITCH + 20 for i in range(n)]
    cx = cols[n // 2] if n % 2 else (cols[0] + cols[-1]) / 2
    top = step(m, cx - 20, y, str(first), act=ACT, trans="T%d" % first)
    yl = y + 100
    bid, fr = bar(m, "and", cols + ([cx] if cx not in cols else []), yl)
    m.edge(top["trans"], bid, S_LINK, exit=BOT, entry=(fr[cx], 0))
    for i, c in enumerate(cols):
        s = step(m, c - 20, yl + 26, str(first + 1 + i), act=ACT, trans="T%d" % (first + 1 + i))
        m.edge(bid, s["step"], S_LINK, exit=(fr[c], 1), entry=TOP)


def and_convergence(m, n, x=0, y=0, first=1):
    cols = [x + i * PITCH + 20 for i in range(n)]
    cx = cols[n // 2] if n % 2 else (cols[0] + cols[-1]) / 2
    yl = y + 60
    bid, fr = bar(m, "and", cols + ([cx] if cx not in cols else []), yl)
    for i, c in enumerate(cols):
        s = step(m, c - 20, y, str(first + i), act=ACT)
        m.edge(s["step"], bid, S_LINK, exit=BOT, entry=(fr[c], 0))
    tid = m.vertex(S_TRANS, cx - 20, yl + 26, 40, 20, "T%d" % first)
    m.edge(bid, tid, S_LINK, exit=(fr[cx], 1), entry=TOP)
    b = step(m, cx - 20, yl + 66, str(first + n), act=ACT, trans="T%d" % (first + 1))
    m.edge(tid, b["step"], S_LINK, exit=BOT, entry=TOP)


# ------------------------------------------------------------ costruttori Ladder
def contact(m, x, y, kind="NO", label="Variable"):
    st = {"NO": NO, "NC": NC, "P": POS, "N": NEG}[kind]
    return m.vertex(st + S_CONTACT, x, y, 60, 40, label)


def coil(m, x, y, kind="", label="Variable"):
    st = {"": COIL, "/": COIL_N, "S": COIL_S, "R": COIL_R}[kind]
    return m.vertex(st + S_CONTACT, x, y, 60, 40, label)


def wire(m, a, b, waypoints=()):
    return m.edge(a, b, S_WIRE, exit=RIGHT, entry=LEFT, waypoints=waypoints)


def node(m, cx, cy):
    return m.vertex(S_NODE, cx - 3, cy - 3, 6, 6)


def branch(m, j1, j1x, c, cy, j2, j2x):
    """Ramo parallelo: dal nodo j1 al contatto c (centro a quota cy) e poi al nodo j2."""
    m.edge(j1, c, S_WIRE, exit=MID, entry=LEFT, waypoints=[(j1x, cy)])
    m.edge(c, j2, S_WIRE, exit=RIGHT, entry=MID, waypoints=[(j2x, cy)])


def fb(m, x, y, inst="Instance", typ="TYPE", ins=("EN", "IN1", "IN2"), outs=("ENO", "OUT1", "OUT2"), w=100):
    rows = max(len(ins), len(outs))
    bh = 30 + rows * 20 + 10
    g = m.group(x, y, w + 40, 20 + bh)
    m.vertex(S_FB_INST, 20, 0, w, 20, inst, parent=g)
    m.vertex(S_FB_BOX, 20, 20, w, bh, typ, parent=g)
    ids = {}
    for i, p in enumerate(ins):
        ids[p] = m.vertex(S_PIN_IN, 0, 20 + 30 + i * 20, 60, 20, p, parent=g)
    for i, p in enumerate(outs):
        ids[p] = m.vertex(S_PIN_OUT, w - 20, 20 + 30 + i * 20, 60, 20, p, parent=g)
    return g, ids, (w + 40, 20 + bh)


# ------------------------------------------------- cartigli importati da Visio
def import_master(m, master, x0=0, y0=0, parent=None, min_font=6):
    w, h = master["w"], master["h"]
    g = parent or m.group(x0, y0, round(w), round(h))

    def label(t):
        html = []
        size = None; align = "left"
        for p in t["paras"]:
            align = p["align"]
            seg = ""
            for s in p["spans"]:
                size = size or s["size"]
                tx = hesc(s["text"])
                seg += "<b>%s</b>" % tx if s["bold"] and tx.strip() else tx
            html.append(seg)
        while html and not html[-1].strip():
            html.pop()
        while html and not html[0].strip():
            html.pop(0)
        fs = max(min_font, round((size or 10) * 100 / 72, 1))
        return "<br>".join(html), fs, {"left": "left", "center": "center", "right": "right"}.get(align, "left")

    texts = list(master["texts"])
    for r in master["rects"]:
        x, y, rw, rh = r["box"]
        val, extra = "", "fontSize=8;"
        for t in texts:
            if all(abs(a - b) < 1.0 for a, b in zip(t["box"], r["box"])):
                val, fs, al = label(t)
                extra = "fontSize=%g;align=%s;" % (fs, al)
                texts.remove(t)
                break
        st = "rounded=0;html=1;whiteSpace=nowrap;fontFamily=Helvetica;verticalAlign=middle;spacingLeft=3;spacingRight=3;" + extra
        st += "fillColor=none;" if not r["fill"] or r["fill"].lower() == "#ffffff" else "fillColor=%s;" % r["fill"]
        st += "strokeWidth=%g;" % max(1, round(r["sw"] / 0.72, 1)) if r["stroke"] else "strokeColor=none;"
        m.vertex(st, round(x, 1), round(y, 1), round(rw, 1), round(rh, 1), val, parent=g)
    for t in texts:
        x, y, tw, th = t["box"]
        val, fs, al = label(t)
        m.vertex("text;" + FONT + "verticalAlign=%s;align=%s;fontSize=%g;spacingLeft=4;"
                 % ({"top": "top", "bottom": "bottom"}.get(t["valign"], "middle"), al, fs),
                 round(x, 1), round(y, 1), round(tw, 1), round(th, 1), val, parent=g)
    return g


LICENSE_HTML = ('<b><font style="font-size:20px">IEC 61131-3 – librerie draw.io</font></b><br>'
                'di Fabrizio Avantaggiato · avafab@gmail.com<br><br>'
                '<font style="font-size:9px">IEC 61131-3 stencils pack by Fabrizio Avantaggiato is licensed under a '
                'Creative Commons Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0).</font>')


def license_card(m, x=0, y=0, w=510, h=150):
    return m.vertex("rounded=0;" + FONT + "fillColor=#00B050;strokeColor=none;fontColor=#FFFFFF;fontSize=12;"
                    "spacing=10;", x, y, w, h, LICENSE_HTML)
