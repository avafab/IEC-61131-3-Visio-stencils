# IEC 61131-3 libraries for draw.io

Two free libraries to draw SFC (GRAFCET) and Ladder diagrams with [draw.io](https://app.diagrams.net).
They are the draw.io version of the Visio stencils in this repository.

| File | Content |
|---|---|
| `IEC61131-3_SFC.xml` | 38 SFC/GRAFCET shapes: steps, transitions, actions, OR/AND divergences and convergences, loops, jumps, frame, title blocks, front page |
| `IEC61131-3_LADDER.xml` | 28 Ladder shapes: NO/NC/P/N contacts, coils, Set/Reset coils, power rails, nodes, function blocks (TON, TOF, TP, CTU, CTD, R_TRIG, F_TRIG, SR, RS) and ready-made rungs |
| `examples/Example_SFC.drawio` | Complete SFC example (same diagram as `example.pdf`) |
| `examples/Example_LADDER.drawio` | Ladder example (same diagram as `example.pdf`) |
| `examples/Exercise_Mixing_plant_SFC.drawio` | SFC exercise: mixing plant on an A4 sheet with frame and title block |

## Open the libraries with one click

Open this link. draw.io starts with both libraries in the left panel:

https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Favafab%2FIEC-61131-3-Visio-stencils%2Fmaster%2Fdrawio%2FIEC61131-3_SFC.xml;Uhttps%3A%2F%2Fraw.githubusercontent.com%2Favafab%2FIEC-61131-3-Visio-stencils%2Fmaster%2Fdrawio%2FIEC61131-3_LADDER.xml

## Open the libraries manually

1. Download the `.xml` files from this folder.
2. In draw.io, select **File → Open Library from → Device...**.
3. Select `IEC61131-3_SFC.xml`, then `IEC61131-3_LADDER.xml`.

You can also use **File → Open Library from → URL...** and paste the "raw" address of the file on GitHub.

The libraries work in app.diagrams.net, draw.io Desktop and the draw.io extension for VS Code.

## How to use the shapes

- Drag a shape from the panel to the page.
- Double-click a shape to change its text (step number, condition, variable name).
- To connect two shapes, move the mouse over a shape and drag from a connection point (×) to the other shape.
- The compound shapes (divergences, convergences, rungs) are already connected. You can move, stretch or delete each part.
- The action block and the function blocks are groups: the first click selects the group, the second click selects the inner part.

**Tip:** draw.io draws new connections with an arrow.
To get connections without an arrow, select a connection from the library, then in **Style** select **Set as Default Style**.

## Rebuild the libraries

The scripts in `scripts/` build the libraries and the examples:

```
python3 drawio/scripts/build_libs.py .
python3 drawio/scripts/example_mix.py .
```

The scripts need `vss2raw` (package `libvisio-tools`) to import the frame and the title blocks from `SFC-GRAFCET.vss`.

## License

IEC 61131-3 stencils pack by Fabrizio Avantaggiato is licensed under a
[Creative Commons Attribution-ShareAlike 4.0 International License](https://creativecommons.org/licenses/by-sa/4.0/).
