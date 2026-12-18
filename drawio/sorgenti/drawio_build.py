"""Mattoncini per costruire celle draw.io (mxGraphModel) e stencil compressi."""
import base64
import json
import urllib.parse
import zlib
from xml.sax.saxutils import escape, quoteattr


def compress(text):
    """Stessa codifica di Graph.compress() di draw.io: URI-encode, deflate raw, base64."""
    data = urllib.parse.quote(text, safe="~()*!.'-_")
    co = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw = co.compress(data.encode("ascii")) + co.flush()
    return base64.b64encode(raw).decode("ascii")


def stencil(xml):
    xml = " ".join(xml.split())
    return "shape=stencil(" + compress(xml) + ");"


def pts(points):
    """Punti di connessione: lista di (x, y) relativi, perimetro disattivato."""
    return "points=" + json.dumps([[round(x, 4), round(y, 4), 0] for x, y in points], separators=(",", ":")) + ";"


class Model:
    def __init__(self):
        self.cells = []
        self.n = 2

    def _id(self):
        self.n += 1
        return "c%d" % self.n

    def vertex(self, style, x, y, w, h, value="", parent="1", cid=None):
        cid = cid or self._id()
        self.cells.append(
            '<mxCell id="%s" value=%s style=%s vertex="1" parent="%s">'
            '<mxGeometry x="%g" y="%g" width="%g" height="%g" as="geometry"/></mxCell>'
            % (cid, quoteattr(value), quoteattr(style), parent, x, y, w, h))
        return cid

    def group(self, x, y, w, h, parent="1"):
        return self.vertex("group;", x, y, w, h, "", parent)

    def edge(self, src=None, tgt=None, style="", exit=None, entry=None, waypoints=(),
             sp=None, tp=None, value="", parent="1"):
        st = style
        if exit:
            st += "exitX=%g;exitY=%g;exitDx=0;exitDy=0;exitPerimeter=0;" % exit
        if entry:
            st += "entryX=%g;entryY=%g;entryDx=0;entryDy=0;entryPerimeter=0;" % entry
        cid = self._id()
        geo = '<mxGeometry relative="1" as="geometry">'
        if sp:
            geo += '<mxPoint x="%g" y="%g" as="sourcePoint"/>' % sp
        if tp:
            geo += '<mxPoint x="%g" y="%g" as="targetPoint"/>' % tp
        if waypoints:
            geo += '<Array as="points">' + "".join('<mxPoint x="%g" y="%g"/>' % p for p in waypoints) + "</Array>"
        geo += "</mxGeometry>"
        attrs = ""
        if src:
            attrs += ' source="%s"' % src
        if tgt:
            attrs += ' target="%s"' % tgt
        self.cells.append('<mxCell id="%s" value=%s style=%s edge="1" parent="%s"%s>%s</mxCell>'
                          % (cid, quoteattr(value), quoteattr(st), parent, attrs, geo))
        return cid

    def xml(self):
        return ('<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
                + "".join(self.cells) + "</root></mxGraphModel>")


def library(entries):
    """entries: lista di dict(title, model, w, h)."""
    items = []
    for e in entries:
        items.append({"xml": e["model"].xml(), "w": e["w"], "h": e["h"],
                      "aspect": "fixed", "title": e["title"]})
    return "<mxlibrary>" + escape(json.dumps(items, indent=2, ensure_ascii=False)) + "</mxlibrary>\n"


def diagram(model, name, pw=827, ph=1169, landscape=False):
    return ('<mxfile host="drawio" type="device"><diagram name=%s id="%s">'
            '<mxGraphModel dx="1000" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
            'arrows="1" fold="1" page="1" pageScale="1" pageWidth="%d" pageHeight="%d" math="0" shadow="0">'
            % (quoteattr(name), name.replace(" ", "-"), pw, ph)
            + model.xml()[len("<mxGraphModel>"):] + "</diagram></mxfile>\n")
