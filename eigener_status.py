# This program let's you create your own TARDOC conform status
#    Copyright (c) 2025 René Tardent. contact me at rtardent@mykolab.com
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <https://www.gnu.org/licenses/>.
# 
# 
# 
# 


import pandas as pd
import sqlite3
from pathlib import Path
from config import DB_PATH, XLSX_PATH


def rebuild_db_from_excel(XLSX_PATH: str, db_path: str):
    organs = pd.read_excel(XLSX_PATH, sheet_name="organs")
    items  = pd.read_excel(XLSX_PATH, sheet_name="items")

    organs.columns = [c.lower().strip() for c in organs.columns]
    items.columns  = [c.lower().strip() for c in items.columns]

    # Validate organs sheet
    req_org = {"organ", "kuerzel"}
    miss = req_org - set(organs.columns)
    if miss:
        raise ValueError(f"'organs' sheet missing columns: {sorted(miss)}")

    organs["organ"] = organs["organ"].astype(str).str.strip()
    organs["kuerzel"] = organs["kuerzel"].astype(str).str.strip()
    organs["bilateral"] = (
        pd.to_numeric(organs["bilateral"].fillna(0), errors="raise")
        .astype(int)
    )

    if organs["organ"].duplicated().any():
        raise ValueError("Duplicate organ in 'organs' sheet.")
    if organs["kuerzel"].duplicated().any():
        raise ValueError("Duplicate kuerzel in 'organs' sheet.")

    # Validate items sheet
    req_items = {"organ", "item_order", "text"}
    miss = req_items - set(items.columns)
    if miss:
        raise ValueError(f"'items' sheet missing columns: {sorted(miss)}")

    if "active" not in items.columns:
        items["active"] = 1

    items["organ"] = items["organ"].astype(str).str.strip()
    items["text"] = items["text"].astype(str).str.strip()
    items["item_order"] = pd.to_numeric(items["item_order"], errors="raise").astype(int)
    items["active"] = pd.to_numeric(items["active"].fillna(1), errors="raise").astype(int)


    # Enforce: every item.organ must exist in organs.organ
    unknown = sorted(set(items["organ"]) - set(organs["organ"]))
    if unknown:
        raise ValueError(f"Items reference unknown organ(s): {unknown}")

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript("""
        DROP TABLE IF EXISTS organ_items;
        DROP TABLE IF EXISTS organs;

        CREATE TABLE organs (
          organ   TEXT PRIMARY KEY,
          kuerzel TEXT NOT NULL UNIQUE,
          bilateral INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE organ_items (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          organ TEXT NOT NULL,
          item_order INTEGER NOT NULL,
          text TEXT NOT NULL,
          active INTEGER NOT NULL DEFAULT 1,
          FOREIGN KEY (organ) REFERENCES organs(organ) ON UPDATE RESTRICT ON DELETE RESTRICT,
          UNIQUE (organ, item_order)
        );
        """)

        # insert organs
        conn.executemany(
            "INSERT INTO organs (organ, kuerzel, bilateral) VALUES (?, ?, ?)",
            organs[["organ", "kuerzel", "bilateral"]].itertuples(index=False, name=None),
        )

        # insert items
        conn.executemany(
            "INSERT INTO organ_items (organ, item_order, text, active) VALUES (?, ?, ?, ?)",
            items[["organ", "item_order", "text", "active"]].itertuples(index=False, name=None),
        )

        conn.commit()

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
                i.text,
                o.bilateral
            FROM organs o
            JOIN organ_items i ON i.organ = o.organ
            WHERE i.active = 1
            ORDER BY o.organ, i.item_order
        """).fetchall()

    for organ, kuerzel, item_order, text, bilateral in rows:
        ORGANE.setdefault(organ, {"kuerzel": kuerzel, "items": {}})
        ORGANE[organ]["items"][int(item_order)] = text

    return ORGANE

def load_bilateral_flags(db_path: str) -> set[str]:
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute("SELECT organ FROM organs WHERE bilateral = 1")
        return {row[0] for row in cur.fetchall()}

if __name__ == "__main__":
    rebuild_db_from_excel(XLSX_PATH, DB_PATH)

    ORGANE = load_organe_from_db(DB_PATH)

    p = Path(DB_PATH).resolve()
    print("DB exists:", p.exists(), "size:", p.stat().st_size if p.exists() else None)
    print("Loaded organs:", list(ORGANE.keys()))
