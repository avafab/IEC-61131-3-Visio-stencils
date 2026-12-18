# Librerie IEC 61131-3 per draw.io

Due librerie gratuite per disegnare SFC (GRAFCET) e Ladder con [draw.io](https://app.diagrams.net).
Sono la versione draw.io delle librerie Visio di questa repository.

| File | Contenuto |
|---|---|
| `IEC61131-3_SFC.xml` | 38 forme SFC/GRAFCET: passi, transizioni, azioni, divergenze e convergenze OR/AND, cicli, salti, cornice, cartigli, frontespizio |
| `IEC61131-3_LADDER.xml` | 28 forme Ladder: contatti NA/NC/P/N, bobine, Set/Reset, barre, nodi, blocchi funzione (TON, TOF, TP, CTU, CTD, R_TRIG, F_TRIG, SR, RS) e rung pronti |
| `esempi/Esempio_SFC.drawio` | Esempio SFC completo (stesso schema di `example.pdf`) |
| `esempi/Esempio_LADDER.drawio` | Esempio Ladder (stesso schema di `example.pdf`) |

## Aprire le librerie con un clic

Apri questo link. draw.io si avvia con le due librerie già nel pannello di sinistra:

https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Favafab%2FIEC-61131-3-Visio-stencils%2Fmaster%2Fdrawio%2FIEC61131-3_SFC.xml;Uhttps%3A%2F%2Fraw.githubusercontent.com%2Favafab%2FIEC-61131-3-Visio-stencils%2Fmaster%2Fdrawio%2FIEC61131-3_LADDER.xml

## Aprire le librerie a mano

1. Scarica i file `.xml` di questa cartella.
2. In draw.io scegli **File → Apri libreria da → Dispositivo...**.
3. Seleziona `IEC61131-3_SFC.xml` e poi `IEC61131-3_LADDER.xml`.

In alternativa: **File → Apri libreria da → URL...** e incolla l'indirizzo "raw" del file su GitHub.

Funziona su app.diagrams.net, draw.io Desktop e l'estensione draw.io per VS Code.

## Come si usano

- Trascina una forma dal pannello sul foglio.
- Fai doppio clic su una forma per cambiare il testo (numero del passo, condizione, nome variabile).
- Per collegare due forme, passa sopra la forma e trascina da un punto di connessione (×) all'altra forma.
- Le forme composte (divergenze, convergenze, rung) sono già collegate. Puoi spostare, allungare o cancellare ogni parte.
- Il blocco azione e i blocchi funzione sono gruppi: un clic seleziona il gruppo, un secondo clic seleziona la parte interna.

**Suggerimento:** draw.io disegna i nuovi collegamenti con la freccia.
Per avere collegamenti senza freccia: seleziona un collegamento della libreria, poi in **Stile** scegli **Imposta come stile predefinito**.

## Rigenerare le librerie

Gli script in `sorgenti/` creano le librerie e gli esempi:

```
python3 drawio/sorgenti/build_libs.py .
```

Lo script richiede `vss2raw` (pacchetto `libvisio-tools`) per importare cornice e cartigli da `SFC-GRAFCET.vss`.

## Licenza

IEC 61131-3 stencils pack by Fabrizio Avantaggiato is licensed under a
[Creative Commons Attribution-ShareAlike 4.0 International License](https://creativecommons.org/licenses/by-sa/4.0/).
