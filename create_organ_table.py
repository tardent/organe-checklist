# creates organe_generated.py from organe_items.db
import sys
import sqlite3
from pathlib import Path

DB_FILENAME = "organe_items.db"
OUT_FILENAME = "organe_generated.py"

def app_dir() -> Path:
    # Works in normal Python and in PyInstaller .exe
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent

def load_organe_from_db(db_path: Path) -> dict:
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

def write_organe_py(organe: dict, output_path: Path):
    output_path = Path(output_path).resolve()
    with output_path.open("w", encoding="utf-8") as f:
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

def main() -> int:
    base = app_dir()
    db_path = base / DB_FILENAME
    out_path = base / OUT_FILENAME

    print("Folder:", base)
    print("DB:", db_path)
    print("Output:", out_path)

    if not db_path.exists():
        print("ERROR: organe_items.db not found next to the program.")
        return 2

    ORGANE = load_organe_from_db(db_path)
    write_organe_py(ORGANE, out_path)
    print("OK: wrote", out_path)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
