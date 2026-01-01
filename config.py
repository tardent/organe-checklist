#pathfile

from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "organe_items.db"
XLSX_PATH = BASE_DIR / "organe_items.xlsx"


HEADER_KUERZEL = "kuerzel"
HEADER_NUMMER = "item_order"
HEADER_TEXT = "text"
HEADER_ACTIVE = "active"
HEADER_BILATERAL = "bilateral"
HEADER_ORGAN = "organ"