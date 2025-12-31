# creates organe_generated.py from the sqlite DB
# is called automatically


import sqlite3
from pathlib import Path
import sys

def load_organe_from_db(db_path: str) -> dict:
    ORGANE = {}
    db_path = Path(db_path).resolve()

    with sqlite3.connect(str(db_path)) as conn:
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
        ORGANE.setdefault(organ, {"kuerzel": kuerzel, "items": {}})
        ORGANE[organ]["items"][int(item_order)] = text

    return ORGANE

def write_organe_py(organe: dict, output_path: str):
    path = Path(output_path).resolve()
    with path.open("w", encoding="utf-8") as f:
        f.write("# Auto-generated file — do not edit manually\n\n")
        f.write("ORGANE = {\n")
        for organ, data in organe.items():
            f.write(f'    "{organ}": {{\n')
            f.write(f'        "kuerzel": "{data["kuerzel"]}",\n')
            f.write('        "items": {\n')
            for k, v in sorted(data["items"].items()):
                f.write(f"            {k}: {v!r},\n")
            f.write("        },\n")
            f.write("    },\n")
        f.write("}\n")

def generate_organe_py(db_path: str = "organe_items.db",
                       out_path: str = "organe_generated.py") -> None:
    organe = load_organe_from_db(db_path)
    write_organe_py(organe, out_path)

def main() -> int:
    db_path = Path("organe_items.db").resolve()
    if not db_path.exists():
        print("ERROR: DB not found:", db_path)
        print("Run the builder first to create organe_items.db")
        return 2

    try:
        generate_organe_py(str(db_path), "organe_generated.py")
        print("OK: wrote", Path("organe_generated.py").resolve())
        return 0
    except Exception as e:
        print("ERROR:", e)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
