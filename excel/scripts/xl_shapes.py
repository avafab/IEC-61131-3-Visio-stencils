"""IEC 61131-3 shapes (SFC and Ladder) as native Excel shapes (DrawingML).

Each shape is a real Excel shape with connection points: connect it with the
Excel connectors (Insert > Shapes > Lines > Connector). Coordinates in pixels.
"""
from xml.sax.saxutils import escape

EMU = 9525  # EMU per pixel
FONT = "Arial"
BLACK = "000000"


def e(v):
    return int(round(v * EMU))


# ------------------------------------------------------------------ geometry
class G(str):
    """Geometry XML that keeps its connection points."""

    def __new__(cls, xml, cxns):
        o = str.__new__(cls, xml)
        o.cxns = list(cxns)
        return o


def custgeom(w, h, paths, cxns, trect=(0, 0, 1, 1)):
    """paths: list of (commands, fill, stroke). commands: ('M',x,y) ('L',x,y) ('C',x1,y1,x2,y2,x3,y3) ('Z',).
    cxns: relative connection points (fx, fy). trect: relative text area (l, t, r, b)."""
    gd, names = [], {}

    def g(axis, f):
        f = round(f, 5)
        if f == 0:
            return "l" if axis == "w" else "t"
        if f == 1:
            return "r" if axis == "w" else "b"
        key = (axis, f)
        if key not in names:
            n = "g%d" % len(names)
            names[key] = n
            gd.append('<a:gd name="%s" fmla="*/ %s %d 100000"/>' % (n, axis, round(f * 100000)))
        return names[key]

    cx = "".join('<a:cxn ang="0"><a:pos x="%s" y="%s"/></a:cxn>' % (g("w", fx), g("h", fy)) for fx, fy in cxns)
    rect = '<a:rect l="%s" t="%s" r="%s" b="%s"/>' % (g("w", trect[0]), g("h", trect[1]), g("w", trect[2]), g("h", trect[3]))
    pw, ph = round(w * 100), round(h * 100)

    def pt(x, y):
        return '<a:pt x="%d" y="%d"/>' % (round(x * 100), round(y * 100))

    pl = []
    for cmds, fill, stroke in paths:
        s = '<a:path w="%d" h="%d"%s%s>' % (pw, ph, "" if fill else ' fill="none"', "" if stroke else ' stroke="0"')
        for c in cmds:
            if c[0] == "M":
                s += "<a:moveTo>%s</a:moveTo>" % pt(*c[1:])
            elif c[0] == "L":
                s += "<a:lnTo>%s</a:lnTo>" % pt(*c[1:])
            elif c[0] == "C":
                s += "<a:cubicBezTo>%s%s%s</a:cubicBezTo>" % (pt(*c[1:3]), pt(*c[3:5]), pt(*c[5:7]))
            elif c[0] == "Z":
                s += "<a:close/>"
        pl.append(s + "</a:path>")
    return G('<a:custGeom><a:avLst/><a:gdLst>%s</a:gdLst><a:ahLst/><a:cxnLst>%s</a:cxnLst>%s<a:pathLst>%s</a:pathLst></a:custGeom>'
            % ("".join(gd), cx, rect, "".join(pl)), cxns)


def box(x0, y0, x1, y1):
    return [("M", x0, y0), ("L", x1, y0), ("L", x1, y1), ("L", x0, y1), ("Z",)]


def seg(x0, y0, x1, y1):
    return [("M", x0, y0), ("L", x1, y1)]


def bg(w, h):  # transparent but clickable background
    return (box(0, 0, w, h), True, False)


RECT_CXN = [(0.5, 0), (0, 0.5), (0.5, 1), (1, 0.5)]  # 0 top, 1 left, 2 bottom, 3 right

FILL_WHITE = '<a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>'
FILL_CLEAR = '<a:solidFill><a:srgbClr val="FFFFFF"><a:alpha val="0"/></a:srgbClr></a:solidFill>'
FILL_BLACK = '<a:solidFill><a:srgbClr val="000000"/></a:solidFill>'
FILL_NONE = '<a:noFill/>'


def line(pt=1.0, color=BLACK, dash=None, head=None, tail=None):
    if pt == 0:
        return '<a:ln><a:noFill/></a:ln>'
    s = '<a:ln w="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>' % (round(pt * 12700), color)
    if dash:
        s += '<a:prstDash val="%s"/>' % dash
    if head:
        s += '<a:headEnd type="%s"/>' % head
    if tail:
        s += '<a:tailEnd type="%s"/>' % tail
    return s + "</a:ln>"


# ------------------------------------------------------------------- scene
class Node:
    pass


class Shape(Node):
    def __init__(self, name, x, y, w, h, geom, fill, ln, text=None, size=10, bold=False, italic=False,
                 align="ctr", anchor="ctr", wrap=False, ins=(1, 1, 1, 1), txbox=False, cxn=None, color=BLACK):
        self.__dict__.update(locals())
        del self.__dict__["self"]
        self.cxn = cxn if cxn is not None else getattr(geom, "cxns", RECT_CXN)
        self.id = None

    def site(self, i):
        fx, fy = self.cxn[i]
        return (self.x + fx * self.w, self.y + fy * self.h)

    def bbox(self):
        return (self.x, self.y, self.x + self.w, self.y + self.h)

    def xml(self, ids):
        self.id = ids()
        nv = '<xdr:nvSpPr><xdr:cNvPr id="%d" name="%s"/><xdr:cNvSpPr%s/></xdr:nvSpPr>' % (
            self.id, escape(self.name, {'"': "&quot;"}), ' txBox="1"' if self.txbox else "")
        sp = ('<xdr:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>%s%s%s</xdr:spPr>'
              % (e(self.x), e(self.y), e(self.w), e(self.h), self.geom, self.fill, self.ln))
        tx = ""
        if self.text is not None:
            l, t, r, b = (e(v) for v in self.ins)
            body = ('<a:bodyPr vertOverflow="overflow" horzOverflow="overflow" wrap="%s" lIns="%d" tIns="%d" '
                    'rIns="%d" bIns="%d" rtlCol="0" anchor="%s"><a:noAutofit/></a:bodyPr><a:lstStyle/>'
                    % ("square" if self.wrap else "none", l, t, r, b, self.anchor))
            paras = self.text if isinstance(self.text, list) else [self.text]
            ps = ""
            for p in paras:
                if isinstance(p, str):
                    p = (p, self.bold)
                txt, bold = p
                rpr = ('<a:rPr lang="en-US" sz="%d" b="%d" i="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill>'
                       '<a:latin typeface="%s"/><a:cs typeface="%s"/></a:rPr>'
                       % (round(self.size * 100), int(bold), int(self.italic), self.color, FONT, FONT))
                ps += '<a:p><a:pPr algn="%s"/>' % self.align
                if txt:
                    ps += '<a:r>%s<a:t>%s</a:t></a:r>' % (rpr, escape(txt))
                ps += '<a:endParaRPr lang="en-US" sz="%d"/></a:p>' % round(self.size * 100)
            tx = "<xdr:txBody>%s%s</xdr:txBody>" % (body, ps)
        return '<xdr:sp macro="" textlink="">%s%s%s</xdr:sp>' % (nv, sp, tx)


class Conn(Node):
    """Connector between two connection sites (or free points)."""

    def __init__(self, a=None, ia=None, b=None, ib=None, p0=None, p1=None, arrow=False, bend=None):
        self.a, self.ia, self.b, self.ib, self.arrow, self.bend = a, ia, b, ib, arrow, bend
        self.p0 = a.site(ia) if a is not None else p0
        self.p1 = b.site(ib) if b is not None else p1

    def bbox(self):
        (x0, y0), (x1, y1) = self.p0, self.p1
        return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))

    def xml(self, ids):
        cid = ids()
        (x0, y0), (x1, y1) = self.p0, self.p1
        straight = abs(x0 - x1) < 0.01 or abs(y0 - y1) < 0.01
        prst = "straightConnector1" if straight else "bentConnector3"
        av = "<a:avLst/>"
        if not straight:
            av = '<a:avLst><a:gd name="adj1" fmla="val %d"/></a:avLst>' % (0 if self.bend == "v" else 100000)
        flip = (' flipH="1"' if x1 < x0 else "") + (' flipV="1"' if y1 < y0 else "")
        st = '<a:stCxn id="%d" idx="%d"/>' % (self.a.id, self.ia) if self.a is not None else ""
        en = '<a:endCxn id="%d" idx="%d"/>' % (self.b.id, self.ib) if self.b is not None else ""
        bx = self.bbox()
        return ('<xdr:cxnSp macro=""><xdr:nvCxnSpPr><xdr:cNvPr id="%d" name="Connector %d"/>'
                '<xdr:cNvCxnSpPr>%s%s</xdr:cNvCxnSpPr></xdr:nvCxnSpPr>'
                '<xdr:spPr><a:xfrm%s><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="%s">%s</a:prstGeom>%s</xdr:spPr></xdr:cxnSp>'
                % (cid, cid, st, en, flip, e(bx[0]), e(bx[1]), e(bx[2] - bx[0]), e(bx[3] - bx[1]), prst, av,
                   line(1, tail="triangle" if self.arrow else None)))


class Group(Node):
    def __init__(self, name, items=None):
        self.name, self.items = name, list(items or [])

    def add(self, *it):
        self.items.extend(it)
        return it[0] if len(it) == 1 else it

    def bbox(self):
        bs = [i.bbox() for i in self.items]
        return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))

    def xml(self, ids):
        gid = ids()
        # shapes before connectors: the connectors need the shape ids
        shapes = [i for i in self.items if not isinstance(i, Conn)]
        conns = [i for i in self.items if isinstance(i, Conn)]
        inner = "".join(i.xml(ids) for i in shapes) + "".join(i.xml(ids) for i in conns)
        x0, y0, x1, y1 = self.bbox()
        off = '<a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/>' % (e(x0), e(y0), e(x1 - x0), e(y1 - y0))
        return ('<xdr:grpSp><xdr:nvGrpSpPr><xdr:cNvPr id="%d" name="%s"/><xdr:cNvGrpSpPr/></xdr:nvGrpSpPr>'
                '<xdr:grpSpPr><a:xfrm>%s%s</a:xfrm></xdr:grpSpPr>%s</xdr:grpSp>'
                % (gid, escape(self.name, {'"': "&quot;"}), off, off.replace("off", "chOff").replace("ext", "chExt"), inner))


def drawing(nodes):
    """Part xl/drawings/drawingN.xml: one absolute anchor for each top-level node."""
    c = [1]

    def ids():
        c[0] += 1
        return c[0]

    anchors = []
    for n in nodes:
        x0, y0, x1, y1 = n.bbox()
        anchors.append('<xdr:absoluteAnchor><xdr:pos x="%d" y="%d"/><xdr:ext cx="%d" cy="%d"/>%s<xdr:clientData/>'
                       '</xdr:absoluteAnchor>' % (e(x0), e(y0), e(x1 - x0), e(y1 - y0), n.xml(ids)))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">' + "".join(anchors) + "</xdr:wsDr>")


# ================================================================ SFC shapes
def step(x, y, label="1", kind="step"):
    w = h = 40
    name = {"step": "Step", "init": "Initial step", "final": "Final step", "macro": "Macro step"}[kind]
    if kind == "init":
        geom = custgeom(w, h, [(box(0, 0, 40, 40), True, True), (box(4, 4, 36, 36), False, True)], RECT_CXN,
                        (0.1, 0.1, 0.9, 0.9))
    elif kind == "macro":
        geom = custgeom(w, h, [(box(0, 0, 40, 40), True, True), (seg(0, 5, 40, 5), False, True),
                               (seg(0, 35, 40, 35), False, True)], RECT_CXN, (0, 0.125, 1, 0.875))
    else:
        geom = custgeom(w, h, [(box(0, 0, 40, 40), True, True)], RECT_CXN)
    return Shape("%s %s" % (name, label), x, y, w, h, geom, FILL_WHITE, line(2.25 if kind == "final" else 1),
                 label, size=10)


def transition(x, y, label="T1", w=200):
    """Transition: symbol on the left (40 px), condition text on the right. Sites: 0 top, 1 bottom."""
    fx = 20 / w
    p = [bg(w, 20), (seg(20, 0, 20, 20), False, True)]
    p += [(seg(8, yy, 32, yy), False, True) for yy in (9, 10, 11)]
    return Shape("Transition", x, y, w, 20, custgeom(w, 20, p, [(fx, 0), (fx, 1)], (44 / w, 0, 1, 1)),
                 FILL_CLEAR, line(1), label, size=9, align="l", ins=(0, 0, 0, 0))


def action(x, y, q="N", name="Action", w=140):
    g = Group("Action")
    qs = g.add(Shape("Qualifier", x, y, 30, 40, '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>', FILL_WHITE,
                     line(1), q, size=9))
    g.add(Shape("Action name", x + 30, y, w - 30, 40, '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>', FILL_WHITE,
                line(1), name, size=9, align="l", ins=(5, 1, 3, 1)))
    return g, qs


def action_box(x, y, name="Action", w=140):
    return Shape("Action", x, y, w, 40, '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>', FILL_WHITE, line(1),
                 name, size=9, align="l", ins=(5, 1, 3, 1))


EVEN = [i / 10 for i in range(11)]


def or_line(x, y, w, fracs=None):
    """OR line (h 10, line in the middle). Sites: one for each fraction, on the line."""
    fr = sorted(set(round(f, 5) for f in (fracs or []) + EVEN))
    s = Shape("OR line", x, y - 5, w, 10, custgeom(w, 10, [bg(w, 10), (seg(0, 5, w, 5), False, True)],
                                                    [(f, 0.5) for f in fr]), FILL_CLEAR, line(1))
    s.fr = fr
    return s


def and_line(x, y, w, fracs=None):
    """AND double line (h 6). Sites: first the top line, then the bottom line."""
    fr = sorted(set(round(f, 5) for f in (fracs or []) + EVEN))
    s = Shape("AND double line", x, y, w, 6,
              custgeom(w, 6, [bg(w, 6), (seg(0, 0, w, 0), False, True), (seg(0, 6, w, 6), False, True)],
                       [(f, 0) for f in fr] + [(f, 1) for f in fr]), FILL_CLEAR, line(1))
    s.fr = fr
    return s


def bar_site(bar, frac, bottom=False):
    i = bar.fr.index(round(frac, 5))
    return i + (len(bar.fr) if bottom else 0)


def text(x, y, w, h, t, size=9, bold=False, italic=False, align="l", anchor="ctr", border=False, wrap=False,
         color=BLACK):
    return Shape("Text", x, y, w, h, '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>',
                 FILL_WHITE if border else FILL_NONE, line(0.75, dash="dash") if border else line(0), t, size=size,
                 bold=bold, italic=italic, align=align, anchor=anchor, wrap=wrap, ins=(4, 2, 4, 2), txbox=True,
                 color=color)


# -------------------------------------------------- SFC compound builders
ACT = ("N", "Action")


def sfc_step(g, x, y, label="1", kind="step", act=None, trans=None, tw=200):
    """Step + (action) + (transition), inside group g. Returns a dict with the shapes."""
    s = g.add(step(x, y, label, kind))
    out = {"step": s, "trans": None, "bottom": y + 40}
    if act:
        if isinstance(act, tuple):
            ag, q = action(x + 60, y, *act)
        else:
            q = ag = action_box(x + 60, y, act)
        g.add(ag)
        g.add(Conn(s, 3, q, 1))
    if trans:
        t = g.add(transition(x, y + 60, trans, tw))
        g.add(Conn(s, 2, t, 0))
        out["trans"] = t
        out["bottom"] = y + 80
    return out


def bar(g, kind, centers, y, pad=10):
    x0 = min(centers) - pad
    w = max(centers) - min(centers) + 2 * pad
    fr = {c: round((c - x0) / w, 5) for c in centers}
    b = (or_line if kind == "or" else and_line)(x0, y, w, list(fr.values()))
    g.add(b)
    return b, fr


PITCH = 240


def _cols(n, x):
    cols = [x + i * PITCH + 20 for i in range(n)]
    cx = cols[n // 2] if n % 2 else (cols[0] + cols[-1]) / 2
    return cols, cx


def or_divergence(g, n, x=0, y=0, first=1):
    cols, cx = _cols(n, x)
    top = sfc_step(g, cx - 20, y, str(first), act=ACT)
    yl = y + 60
    b, fr = bar(g, "or", cols + ([cx] if cx not in cols else []), yl)
    g.add(Conn(top["step"], 2, b, bar_site(b, fr[cx])))
    for i, c in enumerate(cols):
        t = g.add(transition(c - 20, yl + 20, "T%d" % (first + i)))
        g.add(Conn(b, bar_site(b, fr[c]), t, 0))
        s = sfc_step(g, c - 20, yl + 60, str(first + 1 + i), act=ACT, trans="T%d" % (first + n + i))
        g.add(Conn(t, 1, s["step"], 0))


def or_convergence(g, n, x=0, y=0, first=1):
    cols, cx = _cols(n, x)
    yl = y + 100
    b, fr = bar(g, "or", cols + ([cx] if cx not in cols else []), yl)
    for i, c in enumerate(cols):
        s = sfc_step(g, c - 20, y, str(first + i), act=ACT, trans="T%d" % (first + i))
        g.add(Conn(s["trans"], 1, b, bar_site(b, fr[c])))
    s = sfc_step(g, cx - 20, yl + 20, str(first + n), act=ACT, trans="T%d" % (first + n))
    g.add(Conn(b, bar_site(b, fr[cx]), s["step"], 0))


def and_divergence(g, n, x=0, y=0, first=1):
    cols, cx = _cols(n, x)
    top = sfc_step(g, cx - 20, y, str(first), act=ACT, trans="T%d" % first)
    yl = y + 100
    b, fr = bar(g, "and", cols + ([cx] if cx not in cols else []), yl)
    g.add(Conn(top["trans"], 1, b, bar_site(b, fr[cx])))
    for i, c in enumerate(cols):
        s = sfc_step(g, c - 20, yl + 26, str(first + 1 + i), act=ACT, trans="T%d" % (first + 1 + i))
        g.add(Conn(b, bar_site(b, fr[c], True), s["step"], 0))


def and_convergence(g, n, x=0, y=0, first=1):
    cols, cx = _cols(n, x)
    yl = y + 60
    b, fr = bar(g, "and", cols + ([cx] if cx not in cols else []), yl)
    for i, c in enumerate(cols):
        s = sfc_step(g, c - 20, y, str(first + i), act=ACT)
        g.add(Conn(s["step"], 2, b, bar_site(b, fr[c])))
    t = g.add(transition(cx - 20, yl + 26, "T%d" % first))
    g.add(Conn(b, bar_site(b, fr[cx], True), t, 0))
    s = sfc_step(g, cx - 20, yl + 66, str(first + n), act=ACT, trans="T%d" % (first + 1))
    g.add(Conn(t, 1, s["step"], 0))


def jump(g, t, dest, length=40):
    """Jump: downward arrow from transition t, with the number of the target step."""
    x, y = t.site(1)
    g.add(Conn(t, 1, p1=(x, y + length), arrow=True))
    g.add(text(x + 4, y + length - 22, 60, 20, "→ " + dest, size=9, bold=True))


# ============================================================== Ladder shapes
LAD_CXN = [(0, 2 / 3), (1, 2 / 3)]  # 0 left, 1 right (on the wire)
TOP_TXT = (0, 0, 1, 20 / 60)


def _glyph(ch):
    if ch == "P":
        return [[("M", 28, 45), ("L", 28, 35), ("L", 31, 35), ("C", 33.6, 35, 33.6, 40, 31, 40), ("L", 28, 40)]]
    if ch == "N":
        return [[("M", 27, 45), ("L", 27, 35), ("L", 33, 45), ("L", 33, 35)]]
    if ch == "R":
        return _glyph("P") + [seg(30.5, 40, 33, 45)]
    if ch == "S":
        return [[("M", 33, 36.5), ("C", 32, 34.3, 27, 34.5, 27.3, 37.4), ("C", 27.6, 40.2, 33, 39.4, 33, 42.6),
                 ("C", 33, 45.6, 27.4, 45.6, 27, 43.4)]]
    return []


def contact(x, y, kind="NO", label="Variable"):
    p = [bg(60, 60), (seg(0, 40, 24, 40), False, True), (seg(24, 28, 24, 52), False, True),
         (seg(36, 28, 36, 52), False, True), (seg(36, 40, 60, 40), False, True)]
    if kind == "NC":
        p.append((seg(25, 51, 35, 29), False, True))
    p += [(gl, False, True) for gl in _glyph(kind if kind in ("P", "N") else "")]
    name = {"NO": "NO contact", "NC": "NC contact", "P": "P contact", "N": "N contact"}[kind]
    return Shape(name, x, y, 60, 60, custgeom(60, 60, p, LAD_CXN, TOP_TXT), FILL_CLEAR, line(1), label, size=8,
                 anchor="b", ins=(0, 0, 0, 1))


def coil(x, y, kind="", label="Variable"):
    p = [bg(60, 60), (seg(0, 40, 21.5, 40), False, True),
         ([("M", 26, 28), ("C", 20, 34, 20, 46, 26, 52)], False, True),
         ([("M", 34, 28), ("C", 40, 34, 40, 46, 34, 52)], False, True), (seg(38.5, 40, 60, 40), False, True)]
    if kind == "/":
        p.append((seg(26, 50, 34, 30), False, True))
    p += [(gl, False, True) for gl in _glyph(kind if kind in ("S", "R") else "")]
    name = {"": "Coil", "/": "Negated coil", "S": "Set coil", "R": "Reset coil"}[kind]
    return Shape(name, x, y, 60, 60, custgeom(60, 60, p, LAD_CXN, TOP_TXT), FILL_CLEAR, line(1), label, size=8,
                 anchor="b", ins=(0, 0, 0, 1))


def rail(x, y, h=200):
    """Power rail: one site every 10 px."""
    n = int(h // 10)
    return Shape("Power rail", x, y, 6, h,
                 custgeom(6, h, [bg(6, h), (seg(3, 0, 3, h), False, True)], [(0.5, i / n) for i in range(n + 1)]),
                 FILL_CLEAR, line(2))


def node(cx, cy):
    k = 0.5523 * 3
    circ = [("M", 6, 3), ("C", 6, 3 + k, 3 + k, 6, 3, 6), ("C", 3 - k, 6, 0, 3 + k, 0, 3),
            ("C", 0, 3 - k, 3 - k, 0, 3, 0), ("C", 3 + k, 0, 6, 3 - k, 6, 3), ("Z",)]
    return Shape("Node", cx - 3, cy - 3, 6, 6, custgeom(6, 6, [(circ, True, True)], [(0.5, 0.5)]), FILL_BLACK,
                 line(0.75))


def corner(cx, cy):
    """Invisible corner point: keeps all wires of a parallel branch straight."""
    return Shape("Corner", cx - 2, cy - 2, 4, 4, custgeom(4, 4, [bg(4, 4)], [(0.5, 0.5)]), FILL_CLEAR, line(0))


def branch(g, a, ia, b, ib, vertical_first=True):
    """L-shaped wire between two sites, made of two straight connectors and an invisible corner."""
    (x0, y0), (x1, y1) = a.site(ia), b.site(ib)
    k = g.add(corner(x0, y1) if vertical_first else corner(x1, y0))
    g.add(Conn(a, ia, k, 0), Conn(k, 0, b, ib))


def wire(a, ia, b, ib, bend=None):
    return Conn(a, ia, b, ib, bend=bend)


def fb(x, y, inst="Instance", typ="TYPE", ins=("EN", "IN1", "IN2"), outs=("ENO", "OUT1", "OUT2"), w=100):
    """Function block. Sites: first the inputs (left), then the outputs (right)."""
    rows = max(len(ins), len(outs))
    bh = 30 + rows * 20 + 10
    W = w + 40
    p = [bg(W, bh), (box(20, 0, 20 + w, bh), False, True)]
    cx = []
    for i, _ in enumerate(ins):
        py = 30 + i * 20 + 10
        p.append((seg(0, py, 20, py), False, True))
        cx.append((0, py / bh))
    for i, _ in enumerate(outs):
        py = 30 + i * 20 + 10
        p.append((seg(20 + w, py, W, py), False, True))
        cx.append((1, py / bh))
    g = Group("%s block" % typ)
    g.add(text(x + 20, y, w, 20, inst, size=8, align="ctr", anchor="b"))
    body = g.add(Shape("%s block" % typ, x, y + 20, W, bh,
                       custgeom(W, bh, p, cx, (20 / W, 0, (20 + w) / W, 1)), FILL_WHITE, line(1), typ, size=9,
                       bold=True, anchor="t", ins=(0, 3, 0, 0)))
    for i, n in enumerate(ins):
        g.add(text(x + 20, y + 20 + 30 + i * 20, w / 2, 20, n, size=7.5, align="l"))
    for i, n in enumerate(outs):
        g.add(text(x + 20 + w / 2, y + 20 + 30 + i * 20, w / 2, 20, n, size=7.5, align="r"))
    pins = {n: i for i, n in enumerate(ins)}
    pins.update({n: len(ins) + i for i, n in enumerate(outs)})
    return g, body, pins
