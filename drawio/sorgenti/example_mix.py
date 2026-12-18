"""Esercizio SFC: impianto di miscelazione su foglio A4 con cornice e cartiglio."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import raw_import
import shapes as S
from drawio_build import Model, diagram

REPO = sys.argv[1]
masters = raw_import.parse(os.path.join(REPO, "SFC-GRAFCET.vss"))
FRAME, FOOT = masters["Frame"], masters["Footer vertical"]

m = Model()
# foglio: cornice + cartiglio
g = m.group(20, 20, round(FRAME["w"]), round(FRAME["h"]))
S.import_master(m, FRAME, parent=g)
g2 = m.group(0, round(FRAME["h"] - FOOT["h"]), round(FOOT["w"]), round(FOOT["h"]), parent=g)
S.import_master(m, FOOT, parent=g2)

m.vertex("text;html=1;fontSize=18;fontStyle=1;align=left;", 60, 40, 500, 30, "Impianto di miscelazione – SFC (Mixing plant)")

X = 320
s0 = S.step(m, X - 20, 100, "0", kind="init", act=("N", "READY_LAMP"), trans="START AND LEVEL_MIN")
s1 = S.step(m, X - 20, 200, "1", act=("N", "FILL_VALVE"), trans="LEVEL_MAX")
m.edge(s0["trans"], s1["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)

L, R = 180, 460
bar1, f1 = S.bar(m, "and", [L, X, R], 300)
m.edge(s1["trans"], bar1, S.S_LINK, exit=S.BOT, entry=(f1[X], 0))
waits = []
for c, (n, act, tr, w) in ((L, ("2", ("N", "MIXER_MOTOR"), "Step2.T >= T#30s", "4")),
                           (R, ("3", ("N", "HEATER"), "TEMP >= 60.0", "5"))):
    a = S.step(m, c - 20, 326, n, act=act, trans=tr)
    m.edge(bar1, a["step"], S.S_LINK, exit=(f1[c], 1), entry=S.TOP)
    b = S.step(m, c - 20, 426, w)
    m.edge(a["trans"], b["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)
    waits.append((c, b["step"]))
bar2, f2 = S.bar(m, "and", [L, X, R], 486)
for c, sid in waits:
    m.edge(sid, bar2, S.S_LINK, exit=S.BOT, entry=(f2[c], 0))
t4 = m.vertex(S.S_TRANS, X - 20, 512, 40, 20, "TRUE")
m.edge(bar2, t4, S.S_LINK, exit=(f2[X], 1), entry=S.TOP)
s6 = S.step(m, X - 20, 552, "6", act=("N", "DRAIN_VALVE"))
m.edge(t4, s6["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)

L2, R2 = 160, 500
bar3, f3 = S.bar(m, "or", [L2, X, R2], 612)
m.edge(s6["step"], bar3, S.S_LINK, exit=S.BOT, entry=(f3[X], .5))
for c, tr, dest in ((L2, "LEVEL_MIN AND AUTO_MODE", "1"), (R2, "LEVEL_MIN AND NOT AUTO_MODE", "0")):
    t = m.vertex(S.S_TRANS, c - 20, 632, 40, 20, tr)
    m.edge(bar3, t, S.S_LINK, exit=(f3[c], .5), entry=S.TOP)
    m.edge(t, None, S.S_LINK_ARROW + "labelPosition=right;align=left;", exit=S.BOT,
           tp=(c, 712), value="")
    m.vertex("text;html=1;fontSize=12;align=left;fontStyle=1;", c + 6, 700, 80, 20, "→ " + dest)

m.vertex(S.S_COMMENT.replace("fontStyle=2;", "") + "spacing=8;strokeColor=default;dashed=1;", 60, 770, 700, 115,
         "<b>Funzionamento</b><br>"
         "0 – Impianto pronto. Con START e serbatoio vuoto parte il ciclo.<br>"
         "1 – Carico l'acqua fino a LEVEL_MAX.<br>"
         "2 e 3 – In parallelo: mescolo per 30 s e scaldo fino a 60 °C.<br>"
         "4 e 5 – Attesa: il ciclo continua solo quando sono finite tutte e due.<br>"
         "6 – Scarico fino a LEVEL_MIN. Con AUTO_MODE riparto dal passo 1, altrimenti torno al passo 0.")

xml = m.xml()
for k, v in (("TITLE:", "TITLE: Impianto di miscelazione"), ("DWG N:", "DWG N: SFC-01"), ("PAGE:", "PAGE: 1/1"),
             ("CLIENT: ", "CLIENT: Corso PLC")):
    xml = xml.replace("&lt;b&gt;%s&lt;/b&gt;" % k, "&lt;b&gt;%s&lt;/b&gt;" % v, 1)
m.cells = [xml[len('<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>'):-len("</root></mxGraphModel>")]]
out = os.path.join(REPO, "drawio", "esempi", "Esercizio_miscelatore_SFC.drawio")
open(out, "w", encoding="utf-8").write(diagram(m, "Miscelatore SFC"))
print(out)
