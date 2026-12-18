"""Legge l'output di `vss2raw` (libvisio-tools) e restituisce, per ogni master,
rettangoli, linee e caselle di testo in unita' draw.io (100 unita' = 1 pollice)."""
import re
import subprocess

UNIT = 100.0  # unita' draw.io per pollice

_num = re.compile(r"svg:(x|y): (-?[\d.]+)in")


def _attrs(line):
    out = {}
    for m in re.finditer(r"([\w:-]+): ([^,()]+)", line):
        out[m.group(1)] = m.group(2).strip()
    return out


def parse(vss_path):
    raw = subprocess.run(["vss2raw", vss_path], capture_output=True, text=True).stdout
    masters = {}
    cur = None
    style = {}
    text = None
    para = None
    for line in raw.split("\n"):
        s = line.strip()
        if s.startswith("startPage("):
            name = re.search(r"draw:name: (.*?), svg:height", s).group(1).strip()
            a = _attrs(s)
            cur = {"name": name, "w": float(a["svg:width"][:-2]) * UNIT,
                   "h": float(a["svg:height"][:-2]) * UNIT,
                   "rects": [], "lines": [], "texts": []}
            masters[name] = cur
        elif s.startswith("setStyle("):
            style = _attrs(s)
        elif s.startswith("drawPath") and cur is not None:
            acts = re.findall(r"path-action: ([A-Z])(?:, svg:x: (-?[\d.]+)in, svg:y: (-?[\d.]+)in)?", s)
            pts = [(float(x) * UNIT, float(y) * UNIT) for a, x, y in acts if a in "ML" and x]
            kinds = set(a for a, _, _ in acts)
            if not kinds <= {"M", "L", "Z"}:
                continue  # curve o archi: ignorati
            stroke = style.get("draw:stroke", "solid") != "none"
            fill = style.get("draw:fill") == "solid" and style.get("draw:opacity", "100") != "0.0000%"
            sw = float(style.get("svg:stroke-width", "0.01in")[:-2]) * 72
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if "Z" in kinds and len(set(round(x, 1) for x in xs)) == 2 and len(set(round(y, 1) for y in ys)) == 2:
                r = (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
                cur["rects"].append({"box": r, "stroke": stroke, "fill": style.get("draw:fill-color") if fill else None, "sw": sw})
            elif stroke:
                for p, q in zip(pts, pts[1:]):
                    cur["lines"].append({"p": p, "q": q, "sw": sw})
        elif s.startswith("startTextObject") and cur is not None:
            a = _attrs(s)
            box = tuple(float(a[k][:-2]) * UNIT for k in ("svg:x", "svg:y", "svg:width", "svg:height"))
            text = {"box": box, "valign": a.get("draw:textarea-vertical-align", "middle"), "paras": []}
        elif s.startswith("openParagraph") and text is not None:
            para = {"align": _attrs(s).get("fo:text-align", "left"), "spans": []}
        elif s.startswith("openSpan") and para is not None:
            a = _attrs(s)
            para["spans"].append({"size": float(a.get("fo:font-size", "10pt")[:-2]),
                                  "bold": a.get("fo:font-weight") == "bold",
                                  "color": a.get("fo:color", "#000000"), "text": ""})
        elif s.startswith("insertText (") and para is not None and para["spans"]:
            para["spans"][-1]["text"] += s[len("insertText ("):-1].replace("\u2028", " ")
        elif s.startswith("closeParagraph") and text is not None:
            text["paras"].append(para); para = None
        elif s.startswith("endTextObject") and cur is not None:
            if any(sp["text"].strip() for p in text["paras"] for sp in p["spans"]):
                cur["texts"].append(text)
            text = None
    # normalizza: rimuove duplicati e porta l'origine a (0,0)
    for m in masters.values():
        seen = set(); rects = []
        for r in m["rects"]:
            k = tuple(round(v, 1) for v in r["box"])
            if k in seen:
                for rr in rects:
                    if tuple(round(v, 1) for v in rr["box"]) == k:
                        rr["stroke"] = rr["stroke"] or r["stroke"]
                        rr["fill"] = rr["fill"] or r["fill"]
                continue
            seen.add(k); rects.append(r)
        m["rects"] = rects
        allx = [r["box"][0] for r in rects] + [t["box"][0] for t in m["texts"]] + [l["p"][0] for l in m["lines"]]
        ally = [r["box"][1] for r in rects] + [t["box"][1] for t in m["texts"]] + [l["p"][1] for l in m["lines"]]
        if allx:
            ox, oy = min(allx), min(ally)
            for r in rects:
                x, y, w, h = r["box"]; r["box"] = (x - ox, y - oy, w, h)
            for t in m["texts"]:
                x, y, w, h = t["box"]; t["box"] = (x - ox, y - oy, w, h)
            for l in m["lines"]:
                l["p"] = (l["p"][0] - ox, l["p"][1] - oy); l["q"] = (l["q"][0] - ox, l["q"][1] - oy)
    return masters
