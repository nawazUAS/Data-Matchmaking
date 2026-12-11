"""Minimaler, rein lesender XLSX-Reader (nur Standardbibliothek).

Warum kein openpyxl: Die letzte Version (3.1.5) stammt von 2024-06 und erfüllt die
6-Monats-Pflegeregel aus security.md nicht. Für das Lesen einfacher Tabellenblätter
reicht `zipfile` + `xml.etree`. Die Datei wird nie geschrieben oder verändert.

Hinweis zur Sicherheit: Es werden nur lokale, vom Projekt bereitgestellte Dateien
gelesen. Die Dateigröße wird begrenzt; ElementTree löst keine externen Entitäten auf.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}
MAX_BYTES = 20 * 1024 * 1024
_CELL = re.compile(r"([A-Z]+)(\d+)")


class XlsxError(ValueError):
    pass


def _col_index(letters: str) -> int:
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def _text(si: ET.Element) -> str:
    return "".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t"))


def read_sheets(path: str | Path, wanted: set[str]) -> dict[str, list[list[str]]]:
    """Liest die genannten Blätter als Zeilenlisten (Zellwerte als Strings, leer = '')."""
    p = Path(path)
    if not p.is_file() or p.stat().st_size > MAX_BYTES:
        raise XlsxError(f"Datei nicht lesbar oder zu groß: {p}")
    with zipfile.ZipFile(p, "r") as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rel_target = {r.get("Id"): r.get("Target") for r in rels.findall("pr:Relationship", NS)}
        shared: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            sst = ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared = [_text(si) for si in sst.findall("m:si", NS)]
        out: dict[str, list[list[str]]] = {}
        for sh in wb.find("m:sheets", NS):
            name = sh.get("name")
            if name not in wanted:
                continue
            target = rel_target[sh.get(f"{{{NS['r']}}}id")].lstrip("/")
            part = target if target.startswith("xl/") else f"xl/{target}"
            root = ET.fromstring(z.read(part))
            rows: list[list[str]] = []
            for row in root.iter(f"{{{NS['m']}}}row"):
                werte: dict[int, str] = {}
                for c in row.findall("m:c", NS):
                    m = _CELL.match(c.get("r", ""))
                    if not m:
                        continue
                    t = c.get("t")
                    v = c.find("m:v", NS)
                    if t == "s" and v is not None:
                        wert = shared[int(v.text)]
                    elif t == "inlineStr":
                        wert = _text(c.find("m:is", NS))
                    else:
                        wert = v.text if v is not None and v.text is not None else ""
                    werte[_col_index(m.group(1))] = wert
                if werte:
                    rows.append([werte.get(i, "") for i in range(max(werte) + 1)])
            out[name] = rows
    fehlend = wanted - set(out)
    if fehlend:
        raise XlsxError(f"Blätter fehlen: {sorted(fehlend)}")
    return out
