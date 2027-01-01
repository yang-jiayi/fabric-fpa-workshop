# -*- coding: utf-8 -*-
"""Open the workbook in Excel (read-only), recalculate, compare with the stored values, look for errors, export one page image per sheet."""
import glob, os, sys
import openpyxl, win32com.client as wc, pymupdf
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); f = os.path.join(H, "FabricPlanning_SampleData.xlsx"); P = H + r"\pages"; os.makedirs(P, exist_ok=True)
for x in glob.glob(P + r"\*"): os.remove(x)
forms = openpyxl.load_workbook(f); vals = openpyxl.load_workbook(f, data_only=True)
xl = wc.DispatchEx("Excel.Application"); xl.Visible = False; xl.DisplayAlerts = False
try:
    wb = xl.Workbooks.Open(f, ReadOnly=True, UpdateLinks=0); xl.CalculateFullRebuild(); n = bad = err = 0; fonts = set()
    for ws in wb.Worksheets:
        a, b = forms[ws.Name], vals[ws.Name]
        for row in a.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    n += 1; live = ws.Range(c.coordinate).Value; keep = b[c.coordinate].value
                    if not isinstance(live, (int, float)): err += 1; print("ERR", ws.Name, c.coordinate, live, c.value)
                    elif abs(live - keep) > .06: bad += 1; print("DIFF", ws.Name, c.coordinate, live, keep, c.value)
        
        for row in a.iter_rows(max_row=60):
            for c in row:
                if c.font.name != "Yu Gothic UI" or c.font.scheme: fonts.add((ws.Name, c.coordinate, c.font.name, c.font.scheme))
    print("formulas", n, "| errors", err, "| different", bad, "| other fonts", list(fonts)[:4] or "none", "| charts", sum(ws.ChartObjects().Count for ws in wb.Worksheets))
    for i, ws in enumerate(wb.Worksheets, 1):
        last = ws.UsedRange.Row + ws.UsedRange.Rows.Count - 1
        if ws.Name in ("コスト明細", "間接部門予算・実績・見込み", "拠点の実績", "拠点の見込みと案", "子会社の見込み", "見込みと連結会計の照合"):
            cols = {"コスト明細": "L", "間接部門予算・実績・見込み": "R", "拠点の実績": "W", "拠点の見込みと案": "N", "子会社の見込み": "K", "見込みと連結会計の照合": "K"}[ws.Name]; ws.PageSetup.PrintArea = "A1:%s%d" % (cols, 44)
        ws.ExportAsFixedFormat(0, P + r"\s%02d.pdf" % i)
    wb.Close(False)
finally: xl.Quit()
for p in sorted(glob.glob(P + r"\*.pdf")):
    d = pymupdf.open(p); d[0].get_pixmap(dpi=105).save(p[:-4] + ".png"); print(os.path.basename(p), len(d), end=" | ")
