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




import pyperclip
from config import DB_PATH, HEADER_KUERZEL
from create_organ_table import load_organe_from_db


# ------------------ CONFIG ------------------


ORGANE = load_organe_from_db(DB_PATH)

# ------------------ DATA MODEL ------------------
# TODO


# ------------------ INPUT HELPERS ------------------
#TODO

# ------------------ CSV READING ------------------

# actually DB reading but keep for now to sync files
# TODO

# ------------------ UI PRINTING ------------------
# TODO

# ------------------ MAIN WORKFLOW ------------------

def waehle_organe():
    """User wählt, welche Organe untersucht wurden (per Kürzel)."""
    print("Verfügbare Organe:")
    kuerzel_map = {}
    for name, data in ORGANE.items():
        kuerzel = data.get(HEADER_KUERZEL, "").lower()
        if kuerzel:
            print(f"  {kuerzel}: {name}")
            kuerzel_map[kuerzel] = name
        else:
            print(f"  (kein Kürzel): {name}")

    eingabe = input(
        "\nWelche Organe wurden untersucht? "
        "(Kürzel, z.B. h, l, n – durch Komma getrennt): "
    ).strip()

    gewaehlte_namen = []
    if not eingabe:
        return gewaehlte_namen

    for teil in eingabe.split(","):
        k = teil.strip().lower()
        if k in kuerzel_map:
            gewaehlte_namen.append(kuerzel_map[k])
        else:
            print(f"Ignoriere unbekanntes Kürzel: {k!r}")

    return gewaehlte_namen


def bearbeite_organ(organ_name, items, seite=None):
    """
    Fragt für ein Organ (optional mit Seite) welche Punkte auffällig sind,
    sammelt geänderte Texte und Normaltexte.
    Gibt zwei Listen zurück: (auffaellige_texte, normale_texte)
    """
    label = f"{organ_name} {seite}" if seite else organ_name

    print(f"\n{label} – folgende Punkte stehen zur Verfügung:\n")
    for nr, text in items.items():
        print(f"{nr}. {text}")
    print()

    roh = input(
        f"Bei welchen Nummern besteht eine Auffälligkeit bei {label}? "
        "(z.B. 1,3 oder Enter, wenn alles normal): "
    ).strip()

    # alles normal
    if not roh:
        auffaellige_texte = []
        normale_texte = [items[nr] for nr in sorted(items)]
        return auffaellige_texte, normale_texte

    auffaellige_nummern = set()
    for teil in roh.split(","):
        teil = teil.strip()
        if not teil:
            continue
        try:
            nr = int(teil)
        except ValueError:
            print(f"Ignoriere ungültige Eingabe: {teil!r}")
            continue
        if nr in items:
            auffaellige_nummern.add(nr)
        else:
            print(f"Ignoriere unbekannte Nummer {nr} bei {label}")

    geaenderte_items = {}
    for nr in sorted(auffaellige_nummern):
        original = items[nr]
        print(f"\nPunkt {nr}. {original}")
        neu = input("Neue Formulierung für diesen Punkt: ").strip()
        geaenderte_items[nr] = neu if neu else original

    auffaellige_texte = [geaenderte_items[nr] for nr in sorted(geaenderte_items)]
    normale_nummern = [nr for nr in sorted(items) if nr not in auffaellige_nummern]
    normale_texte = [items[nr] for nr in normale_nummern]

    return auffaellige_texte, normale_texte


def main():
    gewaehlte_organe = waehle_organe()
    if not gewaehlte_organe:
        print("Keine gültigen Organe ausgewählt. Programm endet.")
        return

    # hier sammeln wir alles
    alle_auff = []   # Liste von (Organ-Label, Text)
    alle_norm = []   # Liste von (Organ-Label, Text)

    for organ_name in gewaehlte_organe:
        data = ORGANE[organ_name]
        items = data["items"]

        # Für Augen und Ohren: immer rechts + links separat dokumentieren
        # TODO: add bilateral column to db like in Tardoc csv file so that it's not hardcoded
        if organ_name in ("Augen", "Ohren", "Gelenke"):
            for seite in ("rechts", "links"):
                label = f"{organ_name} {seite}"
                auff_liste, norm_liste = bearbeite_organ(organ_name, items, seite=seite)

                for text in auff_liste:
                    alle_auff.append((label, text))
                for text in norm_liste:
                    alle_norm.append((label, text))
        else:
            # alle anderen Organe: wie bisher
            auff_liste, norm_liste = bearbeite_organ(organ_name, items)

            for text in auff_liste:
                alle_auff.append((organ_name, text))
            for text in norm_liste:
                alle_norm.append((organ_name, text))

    # Gruppieren nach Organ-Label für die Ausgabe
    auff_dict = {}
    for organ_label, text in alle_auff:
        auff_dict.setdefault(organ_label, []).append(text)

    norm_dict = {}
    for organ_label, text in alle_norm:
        norm_dict.setdefault(organ_label, []).append(text)

    print("\n" + "=" * 70)
    print("Auffällige Befunde:")
    if not auff_dict:
        print("  Keine auffälligen Befunde.")
    else:
        for organ_label in sorted(auff_dict):
            joined = ", ".join(auff_dict[organ_label])
            print(f"- {organ_label}: {joined}")

    print("\nNormalbefunde:")
    if not norm_dict:
        print("  Keine Normalbefunde.")
    else:
        for organ_label in sorted(norm_dict):
            joined = ", ".join(norm_dict[organ_label])
            print(f"- {organ_label}: {joined}")
    print("=" * 70)


    clipboard_text = "Auffällige Befunde:\n"
    if not auff_dict:
        clipboard_text += "Keine auffälligen Befunde dokumentiert.\n"
    else:
        for organ_label in sorted(auff_dict):
            joined = ", ".join(auff_dict[organ_label])
            clipboard_text += f"{organ_label}: {joined}\n"

    clipboard_text += "\nNormalbefunde:\n"
    if not norm_dict:
        clipboard_text += "Keine Normalbefunde dokumentiert.\n"
    else:
        for organ_label in sorted(norm_dict):
            joined = ", ".join(norm_dict[organ_label])
            clipboard_text += f"{organ_label}: {joined}\n"

    pyperclip.copy(clipboard_text)
    print("\n📋 Der Befund wurde in die Windows-Zwischenablage kopiert!")

if __name__ == "__main__":
    main()
