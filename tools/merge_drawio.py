# -*- coding: utf-8 -*-
"""Merge every single-page .drawio into one multi-page file and validate XML."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "design"

ORDER = [
    "flow-login", "flow-hr", "flow-assessee", "flow-evaluator", "flow-overview",
    "erd",
    "ui-login", "ui-dashboard", "ui-hr", "ui-assessee", "ui-evaluator",
]

HEADER = (
    '<mxfile host="app.diagrams.net" modified="2026-12-15T00:00:00.000Z" '
    'agent="opencode" version="24.7.17" type="device">'
)

diagrams = []
for name in ORDER:
    path = OUT / f"{name}.drawio"
    if not path.exists():
        raise SystemExit(f"missing {path}")
    text = path.read_text(encoding="utf-8")
    try:
        ET.fromstring(text)
    except ET.ParseError as exc:
        raise SystemExit(f"invalid XML in {path.name}: {exc}")
    m = re.search(r"<diagram\b[\s\S]*?</diagram>", text)
    if not m:
        raise SystemExit(f"no <diagram> in {path.name}")
    diagrams.append(m.group(0))

combined = HEADER + "\n" + "\n".join(diagrams) + "\n</mxfile>\n"
target = OUT / "designs-all.drawio"
target.write_text(combined, encoding="utf-8")

# validate the merged file too
ET.fromstring(target.read_text(encoding="utf-8"))
print(f"wrote {target} ({len(diagrams)} pages, {target.stat().st_size} bytes)")
