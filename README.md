# IEC 61131-3 stencils for SFC and Ladder

Shape libraries to draw PLC (Programmable Logic Controller) programs as diagrams,
following the IEC 61131-3 standard:

- **SFC** (Sequential Function Chart, also known as GRAFCET): steps, transitions, actions, OR and AND divergences and convergences, jumps.
- **Ladder** (LD): contacts, coils, power rails, nodes, function blocks (TON, TOF, TP, CTU, CTD, R_TRIG, F_TRIG, SR, RS).

Use them to design and document PLC software, or to sketch a sequence on paper before you write the code in the PLC.

## Three versions: choose your program

The same shapes are available for three programs. Choose the version for the program you use.

| Program | Files | Cost | Best for |
|---|---|---|---|
| **Microsoft Visio** | [`SFC-GRAFCET.vss`](SFC-GRAFCET.vss), [`LADDER.vss`](LADDER.vss) | Visio license | Professional documentation in Visio |
| **draw.io** (diagrams.net) | [`drawio/`](drawio/) | Free | Students and teams; works in the browser, on the desktop and in VS Code |
| **Microsoft Excel** | [`excel/`](excel/) | Excel license | Diagrams that customers can open, change and send as normal Excel files |

### Visio

Open Visio, select **More Shapes → Open Stencil**, and select `SFC-GRAFCET.vss` or `LADDER.vss`.
See [`example.pdf`](example.pdf) and [`example.vsdx`](example.vsdx) for an example.

### draw.io

Open draw.io with both libraries already loaded:
https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Favafab%2FIEC-61131-3-Visio-stencils%2Fmaster%2Fdrawio%2FIEC61131-3_SFC.xml;Uhttps%3A%2F%2Fraw.githubusercontent.com%2Favafab%2FIEC-61131-3-Visio-stencils%2Fmaster%2Fdrawio%2FIEC61131-3_LADDER.xml

Or in draw.io: **File → Open Library from → Device...** and select `drawio/IEC61131-3_SFC.xml` and `drawio/IEC61131-3_LADDER.xml`.
Instructions and examples: [`drawio/README.md`](drawio/README.md).

### Excel

Download [`excel/IEC61131-3_Excel.xlsx`](excel/IEC61131-3_Excel.xlsx), copy the shapes from the **SFC** and **LADDER** sheets and paste them into your sheet.
The workbook has no macros. Instructions and previews: [`excel/README.md`](excel/README.md).

![Excel SFC example](excel/images/SFC_example.png)

## Repository content

```
SFC-GRAFCET.vss, LADDER.vss   Visio stencils
example.pdf, example.vsdx      Visio example
drawio/                        draw.io libraries, examples and build scripts
excel/                         Excel workbook, previews and build scripts
```

## License

IEC 61131-3 stencils pack by Fabrizio Avantaggiato (avafab@gmail.com) is licensed under a
[Creative Commons Attribution-ShareAlike 4.0 International License](https://creativecommons.org/licenses/by-sa/4.0/).
