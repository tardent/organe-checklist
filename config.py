#pathfile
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