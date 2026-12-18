# IEC 61131-3 library for Microsoft Excel

One Excel workbook to draw SFC (GRAFCET) and Ladder diagrams in Excel.
Excel files are easy to send, open and change, so customers and colleagues can edit the diagrams without other software.

- All shapes are native Excel shapes. They are not pictures.
- The workbook has no macros, so it opens without security warnings.
- Each shape has connection points. Connect the shapes with the Excel connectors. When you move a shape, its connectors move with it.

Download: [`IEC61131-3_Excel.xlsx`](IEC61131-3_Excel.xlsx)

## Sheets

| Sheet | Content |
|---|---|
| Read me | Instructions |
| SFC | Steps (normal, initial, macro, final), transitions, actions with qualifier, OR line, AND double line, comment, jump, ready-made blocks (OR/AND divergences and convergences with 2 and 3 branches) |
| LADDER | NO/NC/P/N contacts, normal/negated/Set/Reset coils, node, power rail, function blocks (generic, TON, TOF, TP, CTU, CTD, R_TRIG, F_TRIG, SR, RS), ready-made rungs |
| SFC example | Mixing plant |
| LADDER example | Start, stop and timer |
| Drawing | Empty graph-paper sheet (20 × 20 pixel cells), ready to print on A4 |

## How to use it

1. Open the **SFC** or **LADDER** sheet.
2. Click the border of a shape and copy it (Ctrl+C, on Mac Cmd+C).
3. Go to the **Drawing** sheet or to your own Excel file and paste it (Ctrl+V, on Mac Cmd+V).
4. To change the text, click the shape and type.
5. To connect two shapes, select **Insert → Shapes → Lines → Elbow Connector**. Move the mouse near a shape to see its connection points. Drag from one point to the other.

**Tips**

- Ready-made blocks are groups. To select one shape only, click twice: first the group, then the shape.
- To split a ready-made block: right-click → **Group → Ungroup**.
- To align the shapes to the grid, hold **Alt** (Windows) while you drag.

## Preview

SFC library:

![SFC library](images/SFC_library.png)

Ladder library:

![Ladder library](images/LADDER_library.png)

SFC example:

![SFC example](images/SFC_example.png)

Ladder example:

![Ladder example](images/LADDER_example.png)

## Rebuild the workbook

The scripts in `scripts/` build the workbook. They need Python 3 and [XlsxWriter](https://pypi.org/project/XlsxWriter/):

```
pip install XlsxWriter
python3 excel/scripts/build_excel.py excel/IEC61131-3_Excel.xlsx
```

## License

IEC 61131-3 stencils pack by Fabrizio Avantaggiato is licensed under a
[Creative Commons Attribution-ShareAlike 4.0 International License](https://creativecommons.org/licenses/by-sa/4.0/).
