"""Genera le librerie draw.io IEC 61131-3 (SFC e Ladder) e i diagrammi di esempio.

Uso:  python3 build_libs.py <cartella_repo>
Richiede `vss2raw` (pacchetto libvisio-tools) solo per importare cornice e cartigli
dai file Visio originali (SFC-GRAFCET.vss)."""
import os
import sys

import raw_import
from drawio_build import Model, library, diagram
import shapes as S

REPO = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = os.path.join(REPO, "drawio")
os.makedirs(os.path.join(OUT, "esempi"), exist_ok=True)
masters = raw_import.parse(os.path.join(REPO, "SFC-GRAFCET.vss"))


def entry(title, build, w, h):
    m = Model()
    build(m)
    return {"title": title, "model": m, "w": w, "h": h}


# ============================================================ libreria SFC
sfc = [
    entry("Info e licenza", lambda m: S.license_card(m), 510, 150),
    # --- elementi base
    entry("Passo (Step)", lambda m: m.vertex(S.S_STEP, 0, 0, 40, 40, "1"), 40, 40),
    entry("Passo iniziale (Initial step)", lambda m: m.vertex(S.S_INIT, 0, 0, 40, 40, "0"), 40, 40),
    entry("Macro-passo (Macro step)", lambda m: m.vertex(S.S_MACRO, 0, 0, 40, 40, "M1"), 40, 40),
    entry("Passo finale - bordo spesso (Final step)", lambda m: m.vertex(S.S_FINAL, 0, 0, 40, 40, "9"), 40, 40),
    entry("Transizione (Transition)", lambda m: m.vertex(S.S_TRANS, 0, 0, 40, 20, "T1"), 40, 20),
    entry("Blocco azione con qualificatore (N, S, R, P...)", lambda m: S.action(m, 0, 0), 140, 40),
    entry("Blocco azione semplice (Action box)", lambda m: m.vertex(S.S_ACTION, 0, 0, 140, 40, "Action"), 140, 40),
    entry("Linea OR - divergenza/convergenza", lambda m: m.vertex(S.or_line_style(S.EVEN), 0, 0, 240, 10), 240, 10),
    entry("Doppia linea AND - parallelo/sincronizzazione",
          lambda m: m.vertex(S.and_line_style(S.EVEN), 0, 0, 240, 6), 240, 6),
    entry("Collegamento verticale", lambda m: m.edge(style=S.S_LINK, sp=(0, 0), tp=(0, 40)), 1, 40),
    entry("Collegamento con freccia (ritorno)",
          lambda m: m.edge(style=S.S_LINK_ARROW, sp=(0, 0), tp=(0, -120)), 1, 120),
    entry("Commento", lambda m: m.vertex(S.S_COMMENT, 0, 0, 160, 40, "Comment"), 160, 40),
]


def b_step(m):
    S.step(m, 0, 0, "1", trans="T1")


def b_step_act(m):
    S.step(m, 0, 0, "1", act=S.ACT, trans="T1")


def b_init(m):
    S.step(m, 0, 0, "0", kind="init", trans="T0")


def b_init_act(m):
    S.step(m, 0, 0, "0", kind="init", act=S.ACT, trans="T0")


def b_macro(m):
    S.step(m, 0, 0, "M1", kind="macro", trans="T1")


def b_macro2(m):
    S.step(m, 0, 0, "M1", kind="macro", act="MACRO", trans="T1")


def b_seq(m):
    a = S.step(m, 0, 0, "1", act=S.ACT, trans="T1")
    b = S.step(m, 0, 100, "2", act=S.ACT, trans="T2")
    m.edge(a["trans"], b["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)


def b_loop(m):
    a = S.step(m, 0, 20, "1", kind="init", act=S.ACT, trans="T1")
    b = S.step(m, 0, 120, "2", act=S.ACT, trans="T2")
    m.edge(a["trans"], b["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)
    m.edge(b["trans"], a["step"], S.S_LINK_ARROW, exit=S.BOT, entry=S.TOP,
           waypoints=[(20, 220), (-30, 220), (-30, 0), (20, 0)])


def b_jump(m):
    a = S.step(m, 0, 0, "5", act=S.ACT, trans="T5")
    m.edge(a["trans"], None, S.S_LINK_ARROW + "labelPosition=right;align=left;", exit=S.BOT,
           tp=(20, 130), value="1")


def b_and_sync_t(m, n):
    cols = [20 + i * S.PITCH for i in range(n)]
    cx = cols[n // 2] if n % 2 else (cols[0] + cols[-1]) / 2
    bid, fr = S.bar(m, "and", cols + ([cx] if cx not in cols else []), 0)
    for c in cols:
        m.edge(None, bid, S.S_LINK, entry=(fr[c], 0), sp=(c, -30))
    t = m.vertex(S.S_TRANS, cx - 20, 26, 40, 20, "T1")
    m.edge(bid, t, S.S_LINK, exit=(fr[cx], 1), entry=S.TOP)


def b_and_par_simple(m):
    cols = [20, 20 + S.PITCH]
    bid, fr = S.bar(m, "and", cols + [140], 0)
    m.edge(None, bid, S.S_LINK, entry=(fr[140], 0), sp=(140, -30))
    for c in cols:
        m.edge(bid, None, S.S_LINK, exit=(fr[c], 1), tp=(c, 36))


sfc += [
    entry("Passo + transizione", b_step, 40, 80),
    entry("Passo + azione + transizione", b_step_act, 200, 80),
    entry("Passo iniziale + transizione", b_init, 40, 80),
    entry("Passo iniziale + azione + transizione", b_init_act, 200, 80),
    entry("Macro-passo + transizione", b_macro, 40, 80),
    entry("Macro-passo + azione MACRO + transizione", b_macro2, 200, 80),
    entry("Sequenza di due passi", b_seq, 200, 180),
    entry("Divergenza OR a 2 rami (scelta)", lambda m: S.or_divergence(m, 2), 440, 200),
    entry("Divergenza OR a 3 rami (scelta)", lambda m: S.or_divergence(m, 3), 680, 200),
    entry("Convergenza OR a 2 rami", lambda m: S.or_convergence(m, 2), 440, 200),
    entry("Convergenza OR a 3 rami", lambda m: S.or_convergence(m, 3), 680, 200),
    entry("Divergenza AND a 2 rami (parallelo)", lambda m: S.and_divergence(m, 2), 440, 206),
    entry("Divergenza AND a 3 rami (parallelo)", lambda m: S.and_divergence(m, 3), 680, 206),
    entry("Convergenza AND a 2 rami (sincronizzazione)", lambda m: S.and_convergence(m, 2), 440, 206),
    entry("Convergenza AND a 3 rami (sincronizzazione)", lambda m: S.and_convergence(m, 3), 680, 206),
    entry("Parallelo AND semplice (2 rami)", b_and_par_simple, 280, 66),
    entry("Sincronizzazione AND + transizione (2 rami)", lambda m: b_and_sync_t(m, 2), 280, 76),
    entry("Sincronizzazione AND + transizione (3 rami)", lambda m: b_and_sync_t(m, 3), 520, 76),
    entry("Ciclo: ritorno al passo iniziale (Loop)", b_loop, 250, 220),
    entry("Salto a un passo (Jump)", b_jump, 200, 130),
]

FOOT_H, FOOT_V, FRAME, FRONT = (masters[k] for k in
                                ("Footer Horizontal", "Footer vertical", "Frame", "Front page"))


def b_sheet(m):
    g = m.group(0, 0, round(FRAME["w"]), round(FRAME["h"]))
    S.import_master(m, FRAME, parent=g)
    g2 = m.group(0, round(FRAME["h"] - FOOT_V["h"]), round(FOOT_V["w"]), round(FOOT_V["h"]), parent=g)
    S.import_master(m, FOOT_V, parent=g2)


sfc += [
    entry("Cartiglio orizzontale (Footer horizontal)", lambda m: S.import_master(m, FOOT_H),
          round(FOOT_H["w"]), round(FOOT_H["h"])),
    entry("Cartiglio verticale (Footer vertical)", lambda m: S.import_master(m, FOOT_V),
          round(FOOT_V["w"]), round(FOOT_V["h"])),
    entry("Cornice A4 (Frame)", lambda m: S.import_master(m, FRAME), round(FRAME["w"]), round(FRAME["h"])),
    entry("Foglio A4: cornice + cartiglio", b_sheet, round(FRAME["w"]), round(FRAME["h"])),
    entry("Frontespizio (Front page)", lambda m: S.import_master(m, FRONT), round(FRONT["w"]), round(FRONT["h"])),
]

# ========================================================== libreria Ladder
def b_node(m):
    n = S.node(m, 30, 10)
    m.edge(None, n, S.S_WIRE, entry=S.MID, sp=(0, 10))
    m.edge(n, None, S.S_WIRE, exit=S.MID, tp=(60, 10))
    m.edge(n, None, S.S_WIRE, exit=S.MID, tp=(30, 40))


lad = [
    entry("Info e licenza", lambda m: S.license_card(m), 510, 150),
    entry("Contatto NA (NO)", lambda m: S.contact(m, 0, 0, "NO"), 60, 40),
    entry("Contatto NC", lambda m: S.contact(m, 0, 0, "NC"), 60, 40),
    entry("Contatto fronte di salita (P)", lambda m: S.contact(m, 0, 0, "P"), 60, 40),
    entry("Contatto fronte di discesa (N)", lambda m: S.contact(m, 0, 0, "N"), 60, 40),
    entry("Bobina (Coil)", lambda m: S.coil(m, 0, 0, ""), 60, 40),
    entry("Bobina negata", lambda m: S.coil(m, 0, 0, "/"), 60, 40),
    entry("Bobina Set (S)", lambda m: S.coil(m, 0, 0, "S"), 60, 40),
    entry("Bobina Reset (R)", lambda m: S.coil(m, 0, 0, "R"), 60, 40),
    entry("Barra di alimentazione (Vertical net)", lambda m: m.vertex(S.S_RAIL, 0, 0, 6, 200), 6, 200),
    entry("Collegamento corto (Short net)", lambda m: m.edge(style=S.S_WIRE, sp=(0, 0), tp=(40, 0)), 40, 1),
    entry("Collegamento lungo (Long net)", lambda m: m.edge(style=S.S_WIRE, sp=(0, 0), tp=(80, 0)), 80, 1),
    entry("Nodo di collegamento (diramazione)", b_node, 60, 30),
    entry("Blocco funzione generico (Block)", lambda m: S.fb(m, 0, 0), 140, 120),
]
for typ, ins, outs in [("TON", ("IN", "PT"), ("Q", "ET")), ("TOF", ("IN", "PT"), ("Q", "ET")),
                       ("TP", ("IN", "PT"), ("Q", "ET")), ("CTU", ("CU", "R", "PV"), ("Q", "CV")),
                       ("CTD", ("CD", "LD", "PV"), ("Q", "CV")), ("R_TRIG", ("CLK",), ("Q",)),
                       ("F_TRIG", ("CLK",), ("Q",)), ("SR", ("S1", "R"), ("Q1",)), ("RS", ("S", "R1"), ("Q1",))]:
    rows = max(len(ins), len(outs))
    lad.append(entry("Blocco %s" % typ, lambda m, t=typ, i=ins, o=outs: S.fb(m, 0, 0, inst=t[0] + "1", typ=t, ins=i, outs=o),
                     140, 60 + rows * 20))


def r_simple(m):
    a = S.contact(m, 20, 0, "NO", "Input")
    c = S.coil(m, 300, 0, "", "Output")
    S.wire(m, a, c)


def r_series(m):
    a = S.contact(m, 20, 0, "NO", "Input_1")
    b = S.contact(m, 120, 0, "NO", "Input_2")
    c = S.coil(m, 300, 0, "", "Output")
    S.wire(m, a, b); S.wire(m, b, c)


def r_parallel(m):
    j1 = S.node(m, 10, 20)
    a = S.contact(m, 40, 0, "NO", "Input_1")
    b = S.contact(m, 40, 60, "NO", "Input_2")
    j2 = S.node(m, 130, 20)
    c = S.coil(m, 300, 0, "", "Output")
    m.edge(j1, a, S.S_WIRE, exit=S.MID, entry=S.LEFT)
    m.edge(a, j2, S.S_WIRE, exit=S.RIGHT, entry=S.MID)
    S.branch(m, j1, 10, b, 80, j2, 130)
    m.edge(j2, c, S.S_WIRE, exit=S.MID, entry=S.LEFT)


def r_selfhold(m):
    j1 = S.node(m, 10, 20)
    a = S.contact(m, 40, 0, "NO", "Start")
    b = S.contact(m, 40, 60, "NO", "Motor")
    j2 = S.node(m, 130, 20)
    s = S.contact(m, 160, 0, "NC", "Stop")
    c = S.coil(m, 300, 0, "", "Motor")
    m.edge(j1, a, S.S_WIRE, exit=S.MID, entry=S.LEFT)
    m.edge(a, j2, S.S_WIRE, exit=S.RIGHT, entry=S.MID)
    S.branch(m, j1, 10, b, 80, j2, 130)
    m.edge(j2, s, S.S_WIRE, exit=S.MID, entry=S.LEFT)
    S.wire(m, s, c)


def r_rails(m):
    l = m.vertex(S.S_RAIL, 0, 0, 6, 200)
    r = m.vertex(S.S_RAIL, 400, 0, 6, 200)
    a = S.contact(m, 60, 20, "NO", "Input")
    c = S.coil(m, 280, 20, "", "Output")
    m.edge(l, a, S.S_WIRE, exit=(0.5, 0.2), entry=S.LEFT)
    S.wire(m, a, c)
    m.edge(c, r, S.S_WIRE, exit=S.RIGHT, entry=(0.5, 0.2))


lad += [
    entry("Rung: contatto + bobina", r_simple, 360, 40),
    entry("Rung: contatti in serie (AND)", r_series, 360, 40),
    entry("Rung: contatti in parallelo (OR)", r_parallel, 360, 100),
    entry("Rung: autoritenuta marcia/arresto", r_selfhold, 360, 100),
    entry("Rung con barre di alimentazione", r_rails, 406, 200),
]

with open(os.path.join(OUT, "IEC61131-3_SFC.xml"), "w", encoding="utf-8") as f:
    f.write(library(sfc))
with open(os.path.join(OUT, "IEC61131-3_LADDER.xml"), "w", encoding="utf-8") as f:
    f.write(library(lad))


# ========================================================= esempi (da example.pdf)
def example_sfc():
    m = Model()
    S.license_card(m, 160, 20)
    X = 380  # asse principale
    s01 = S.step(m, X - 20, 210, "0.1", kind="init", trans="T0")
    s02 = S.step(m, X - 20, 310, "0.2", act=S.ACT)
    m.edge(s01["trans"], s02["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)
    L, R = X - 140, X + 140
    bid, fr = S.bar(m, "or", [L, X, R], 370)
    m.edge(s02["step"], bid, S.S_LINK, exit=S.BOT, entry=(fr[X], .5))
    branches = []
    for c, names, kinds, acts in [(L, ("T1", "0.3", "T2", "0.4", "T3"), ("step", "step"), (S.ACT, S.ACT)),
                                  (R, ("T4", "0.5", "T5", "0.6", "T6"), ("step", "macro"), (S.ACT, "MACRO"))]:
        t = m.vertex(S.S_TRANS, c - 20, 390, 40, 20, names[0])
        m.edge(bid, t, S.S_LINK, exit=(fr[c], .5), entry=S.TOP)
        a = S.step(m, c - 20, 430, names[1], kind=kinds[0], act=acts[0], trans=names[2])
        m.edge(t, a["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)
        b = S.step(m, c - 20, 530, names[3], kind=kinds[1], act=acts[1], trans=names[4])
        m.edge(a["trans"], b["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)
        branches.append(b["trans"])
    bid2, fr2 = S.bar(m, "or", [L, X, R], 630)
    for c, t in zip((L, R), branches):
        m.edge(t, bid2, S.S_LINK, exit=S.BOT, entry=(fr2[c], .5))
    s07 = S.step(m, X - 20, 650, "0.7", act=S.ACT, trans="T7")
    m.edge(bid2, s07["step"], S.S_LINK, exit=(fr2[X], .5), entry=S.TOP)
    bid3, fr3 = S.bar(m, "and", [L, X, R], 750)
    m.edge(s07["trans"], bid3, S.S_LINK, exit=S.BOT, entry=(fr3[X], 0))
    ends = []
    for c, n in [(L, ("0.8", "T8", "0.9")), (R, ("1.0", "T9", "1.1"))]:
        a = S.step(m, c - 20, 776, n[0], act=S.ACT, trans=n[1])
        m.edge(bid3, a["step"], S.S_LINK, exit=(fr3[c], 1), entry=S.TOP)
        b = S.step(m, c - 20, 876, n[2], act=S.ACT)
        m.edge(a["trans"], b["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)
        ends.append(b["step"])
    bid4, fr4 = S.bar(m, "and", [L, X, R], 936)
    for c, e in zip((L, R), ends):
        m.edge(e, bid4, S.S_LINK, exit=S.BOT, entry=(fr4[c], 0))
    t10 = m.vertex(S.S_TRANS, X - 20, 962, 40, 20, "T10")
    m.edge(bid4, t10, S.S_LINK, exit=(fr4[X], 1), entry=S.TOP)
    s12 = S.step(m, X - 20, 1002, "1.2", act=S.ACT, trans="T11")
    m.edge(t10, s12["step"], S.S_LINK, exit=S.BOT, entry=S.TOP)
    m.edge(s12["trans"], s01["step"], S.S_LINK_ARROW, exit=S.BOT, entry=S.TOP,
           waypoints=[(X, 1100), (X - 330, 1100), (X - 330, 190), (X, 190)])
    return m


def example_ladder():
    m = Model()
    S.license_card(m, 160, 20)
    l = m.vertex(S.S_RAIL, 60, 220, 6, 460)
    r = m.vertex(S.S_RAIL, 740, 220, 6, 460)
    # rung 1
    a = S.contact(m, 100, 240, "NO", "Start button")
    b = S.contact(m, 200, 240, "NO", "Machine ready")
    c = S.coil(m, 640, 240, "S", "Start cycle")
    m.edge(l, a, S.S_WIRE, exit=(0.5, 40 / 460), entry=S.LEFT)
    S.wire(m, a, b); S.wire(m, b, c)
    m.edge(c, r, S.S_WIRE, exit=S.RIGHT, entry=(0.5, 40 / 460))
    # rung 2
    j1 = S.node(m, 80, 360)
    d = S.contact(m, 100, 340, "NO", "Stop button")
    e = S.contact(m, 100, 400, "NC", "Machine ready")
    j2 = S.node(m, 190, 360)
    f = S.coil(m, 640, 340, "R", "Start cycle")
    m.edge(l, j1, S.S_WIRE, exit=(0.5, 140 / 460), entry=S.MID)
    m.edge(j1, d, S.S_WIRE, exit=S.MID, entry=S.LEFT)
    m.edge(d, j2, S.S_WIRE, exit=S.RIGHT, entry=S.MID)
    S.branch(m, j1, 80, e, 420, j2, 190)
    m.edge(j2, f, S.S_WIRE, exit=S.MID, entry=S.LEFT)
    m.edge(f, r, S.S_WIRE, exit=S.RIGHT, entry=(0.5, 140 / 460))
    # rung 3: blocco funzione
    g = S.contact(m, 100, 530, "NO", "Machine ready")
    gid, pins, _ = S.fb(m, 380, 490, inst="Drive 1", typ="DRIVE")
    m.edge(l, g, S.S_WIRE, exit=(0.5, 330 / 460), entry=S.LEFT)
    m.edge(g, pins["EN"], S.S_WIRE, exit=S.RIGHT, entry=S.LEFT)
    m.edge(pins["ENO"], r, S.S_WIRE, exit=S.RIGHT, entry=(0.5, 330 / 460))
    return m


with open(os.path.join(OUT, "esempi", "Esempio_SFC.drawio"), "w", encoding="utf-8") as f:
    f.write(diagram(example_sfc(), "Esempio SFC"))
with open(os.path.join(OUT, "esempi", "Esempio_LADDER.drawio"), "w", encoding="utf-8") as f:
    f.write(diagram(example_ladder(), "Esempio Ladder"))
print("SFC:", len(sfc), "forme  | Ladder:", len(lad), "forme")
