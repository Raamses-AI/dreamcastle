#!/usr/bin/env python3
"""Generate a weekly timesheet .xlsx — zero dependencies (stdlib zipfile + OOXML).

Self-validates before exiting: zip integrity + XML parse of every part.
"""
import argparse
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cell(ref, style=None, text=None, formula=None):
    s = f' s="{style}"' if style is not None else ""
    if formula is not None:
        return f'<c r="{ref}"{s}><f>{esc(formula)}</f></c>'
    if text is not None:
        return f'<c r="{ref}"{s} t="inlineStr"><is><t>{esc(text)}</t></is></c>'
    return f'<c r="{ref}"{s}/>'


def build_sheet(title: str, n_rows: int) -> str:
    first, last = 6, 6 + n_rows - 1
    total_row = last + 1
    rows = [f'<row r="1">{cell("A1", 1, title)}</row>',
            f'<row r="2">{cell("A2", 7, "Developer:")}{cell("B2", 3)}</row>',
            f'<row r="3">{cell("A3", 7, "Week of:")}{cell("B3", 3)}</row>',
            f'<row r="5">{cell("A5", 2, "Jira Ticket")}{cell("B5", 2, "Description")}{cell("C5", 2, "Hours")}</row>']
    for r in range(first, last + 1):
        rows.append(f'<row r="{r}">{cell(f"A{r}", 3)}{cell(f"B{r}", 3)}{cell(f"C{r}", 4)}</row>')
    rows.append(f'<row r="{total_row}">{cell(f"A{total_row}", 5, "TOTAL")}'
                f'{cell(f"C{total_row}", 6, formula=f"SUM(C{first}:C{last})")}</row>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<cols><col min="1" max="1" width="18" customWidth="1"/>'
            '<col min="2" max="2" width="55" customWidth="1"/>'
            '<col min="3" max="3" width="10" customWidth="1"/></cols>'
            '<sheetData>' + "".join(rows) + '</sheetData></worksheet>')


STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<numFmts count="1"><numFmt numFmtId="164" formatCode="0.0"/></numFmts>'
          '<fonts count="3">'
          '<font><sz val="11"/><name val="Calibri"/></font>'
          '<font><b/><sz val="14"/><name val="Calibri"/></font>'
          '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
          '<fills count="3">'
          '<fill><patternFill patternType="none"/></fill>'
          '<fill><patternFill patternType="gray125"/></fill>'
          '<fill><patternFill patternType="solid"><fgColor rgb="FFD9D9D9"/><bgColor indexed="64"/></patternFill></fill>'
          '</fills>'
          '<borders count="2">'
          '<border><left/><right/><top/><bottom/><diagonal/></border>'
          '<border><left style="thin"><color indexed="64"/></left><right style="thin"><color indexed="64"/></right>'
          '<top style="thin"><color indexed="64"/></top><bottom style="thin"><color indexed="64"/></bottom><diagonal/></border>'
          '</borders>'
          '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
          '<cellXfs count="8">'
          '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
          '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
          '<xf numFmtId="0" fontId="2" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>'
          '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"/>'
          '<xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyNumberFormat="1"/>'
          '<xf numFmtId="0" fontId="2" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1"/>'
          '<xf numFmtId="164" fontId="2" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyNumberFormat="1"/>'
          '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
          '</cellXfs>'
          '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
          '</styleSheet>')

CONTENT_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                 '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                 '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                 '</Types>')

RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        '</Relationships>')

WORKBOOK = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Timesheet" sheetId="1" r:id="rId1"/></sheets></workbook>')

WORKBOOK_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
                 '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                 '</Relationships>')


def main():
    ap = argparse.ArgumentParser(description="Generate a weekly timesheet .xlsx (zero deps).")
    ap.add_argument("--out", default="weekly-timesheet.xlsx", help="output path")
    ap.add_argument("--rows", type=int, default=12, help="number of input rows (default 12)")
    ap.add_argument("--title", default="Weekly Timesheet", help="sheet title text")
    args = ap.parse_args()
    if args.rows < 1:
        ap.error("--rows must be >= 1")

    out = Path(args.out)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("xl/workbook.xml", WORKBOOK)
        z.writestr("xl/_rels/workbook.xml.rels", WORKBOOK_RELS)
        z.writestr("xl/styles.xml", STYLES)
        z.writestr("xl/worksheets/sheet1.xml", build_sheet(args.title, args.rows))

    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None, "zip integrity check failed"
        for name in z.namelist():
            ET.fromstring(z.read(name))
    print(f"wrote {out} ({out.stat().st_size} bytes, {args.rows} input rows), all parts valid XML")


if __name__ == "__main__":
    main()
