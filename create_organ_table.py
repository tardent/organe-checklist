# creates a sqlite database using the users excel file
# is called automatically

import sqlite3
from pathlib import Path

def load_organe_from_db(db_path: str) -> dict:
    ORGANE = {}

    db_path = Path(db_path).resolve()

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")

        rows = conn.execute("""
            SELECT
                o.organ,
                o.kuerzel,
                i.item_order,
                i.text
            FROM organs o
            JOIN organ_items i ON i.organ = o.organ
            WHERE i.active = 1
            ORDER BY o.organ, i.item_order
        """).fetchall()

    for organ, kuerzel, item_order, text in rows:
        if organ not in ORGANE:
            ORGANE[organ] = {
                "kuerzel": kuerzel,
                "items": {}
            }

        ORGANE[organ]["items"][int(item_order)] = text

    return ORGANE

def write_organe_py(organe: dict, output_path: str):
    from pathlib import Path

    path = Path(output_path).resolve()

    with path.open("w", encoding="utf-8") as f:
        f.write("# Auto-generated file — do not edit manually\n\n")
        f.write("ORGANE = {\n")

        for organ, data in organe.items():
            f.write(f'    "{organ}": {{\n')
            f.write(f'        "kuerzel": "{data["kuerzel"]}",\n')
            f.write("        \"items\": {\n")

            for k, v in sorted(data["items"].items()):
                f.write(f"            {k}: {v!r},\n")

            f.write("        },\n")
            f.write("    },\n")

        f.write("}\n")

ORGANE = load_organe_from_db("organe_items.db")
write_organe_py(ORGANE, "organe_generated.py")
