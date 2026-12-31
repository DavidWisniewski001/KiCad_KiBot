"""Fills in missing root schematic IDs in KiCad 10 project files.

KiCad 10 can save an all-zero ID when the board is saved before the schematic was opened.
KiBot then stops with "Missing sheet instance". Run from the project folder.
"""
import json
import re
from pathlib import Path

NO_ID = "00000000-0000-0000-0000-000000000000"

for project in Path(".").glob("*.kicad_pro"):
    text = project.read_text(encoding="utf-8")
    data = json.loads(text)
    changed = False
    for sheet in (data.get("schematic") or {}).get("top_level_sheets") or []:
        schematic = Path(sheet.get("filename", ""))
        if sheet.get("uuid") != NO_ID or not schematic.is_file():
            continue
        # The first uuid in the file is the one of the schematic itself
        found = re.search(r'\(uuid\s+"?([0-9a-fA-F-]{36})', schematic.read_text(encoding="utf-8"))
        if found:
            sheet["uuid"] = found.group(1)
            changed = True
    if changed:
        project.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Added the missing schematic ID to {project}")
