"""Erzeugt das Power-BI-Projekt (PBIP: Modell als TMDL, Report als PBIR) aus src/modell.py.

Aufruf im Projektordner:  python src/pbip_erzeugen.py
Ergebnis:                 powerbi/Tankstelle.pbip (mit SemanticModel- und Report-Ordner)
Voraussetzung:            data/model/*.parquet (Notebook 16), reports/befunde.csv (Notebook 06),
                          docs/erkenntnisse.md (wird hier nach reports/erkenntnisse.csv übertragen)

Warum ein Skript: Tabellen und Beziehungen kommen aus derselben Quelle wie Diagramm (07) und Export (16).
Ändert sich das Modell, wird das Projekt neu erzeugt statt von Hand nachgezogen.
"""
import csv
import os
import json
import re
import shutil
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "src"))
from modell import MODELL, BEZIEHUNGEN  # noqa: E402

NAME = "Tankstelle"
OUT = ROOT / "powerbi"
SM = OUT / f"{NAME}.SemanticModel"
RP = OUT / f"{NAME}.Report"
MASS = "_Kennzahlen"                     # Tabelle, die nur Measures enthält
PROJEKT_WINDOWS = "D:\\Projekte\\business_case_tankstelle\\"   # Standardpfad, falls nicht unter Windows erzeugt


def guid():
    return str(uuid.uuid4())


def schreibe(pfad, text):
    # UTF-8 ohne BOM, Zeilenende LF (so erwartet Power BI Desktop die Projektdateien)
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def schreibe_json(pfad, obj):
    schreibe(pfad, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


# ---------------------------------------------------------------------------
# 1) Erkenntnisse: docs/erkenntnisse.md → reports/erkenntnisse.csv (für die Report-Tabellen)
# ---------------------------------------------------------------------------
def erkenntnisse_exportieren():
    zeilen = []
    for z in (ROOT / "docs" / "erkenntnisse.md").read_text(encoding="utf-8").splitlines():
        if not z.startswith("| EK-"):
            continue
        teile = [t.strip() for t in z.strip().strip("|").split("|")]
        nr, hyp, erk, beleg, bedeutung = teile[0], teile[1], teile[2], teile[3], teile[4]
        ergebnis = re.search(r"\*\*(bestätigt|widerlegt|teilweise)\*\*", hyp)
        titel = re.match(r"\*\*(.+?)\*\*", erk)
        nb = re.search(r"`(\d\d)_", beleg)
        sauber = lambda t: re.sub(r"[*`]", "", t)
        zeilen.append({
            "nr": nr, "notebook": nb.group(1) if nb else "",
            "ergebnis": ergebnis.group(1) if ergebnis else "",
            "titel": sauber(titel.group(1)).rstrip(":") if titel else sauber(erk)[:80],
            "hypothese": sauber(hyp.split("→")[0]).strip(),
            "erkenntnis": sauber(erk), "bedeutung": sauber(bedeutung),
        })
    with open(ROOT / "reports" / "erkenntnisse.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=";", quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(zeilen)
    return len(zeilen)


# ---------------------------------------------------------------------------
# 2) Semantisches Modell (TMDL)
# ---------------------------------------------------------------------------
TMDL_TYP = {"string": "string", "int": "int64", "float": "double", "bool": "boolean", "date": "dateTime", "datetime": "dateTime"}
M_TYP = {"string": "type text", "int": "Int64.Type", "float": "type number", "bool": "type logical",
         "date": "type date", "datetime": "type datetime"}
FORMAT = {"date": "dd.MM.yyyy", "datetime": "dd.MM.yyyy HH:mm:ss", "float": "#,0.00", "int": "0"}


def m_block(zeilen):
    # Power-Query-Ausdruck als TMDL-Block (Einrückung: 4 Tabs vor jeder Zeile)
    return "\n".join("\t\t\t\t" + z for z in zeilen)


def spalte(name, typ, sort_by=None, versteckt=False):
    t = [f"\tcolumn {name}", f"\t\tdataType: {TMDL_TYP[typ]}"]
    if typ in FORMAT:
        t.append(f"\t\tformatString: {FORMAT[typ]}")
    if versteckt:
        t.append("\t\tisHidden")
    t += [f"\t\tlineageTag: {guid()}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {name}"]
    if sort_by:
        t.append(f"\t\tsortByColumn: {sort_by}")
    t += ["", "\t\tannotation SummarizationSetBy = Automatic", ""]
    return "\n".join(t)


def parquet_tabelle(name, felder, extra_m=None, extra_spalten=(), berechnet=""):
    typen = ", ".join('{"%s", %s}' % (f, M_TYP[t]) for f, t, _ in felder)
    m = ["let",
         f'    Quelle = Parquet.Document(File.Contents(ProjektOrdner & "data\\model\\{name}.parquet")),',
         f"    Typen = Table.TransformColumnTypes(Quelle, {{{typen}}})"]
    letzter = "Typen"
    for schritt in (extra_m or []):
        m[-1] += ","
        m.append("    " + schritt)
        letzter = schritt.split("=")[0].strip()
    m += ["in", f"    {letzter}"]
    sort = {"wochentag": "wochentag_nr"}
    teile = [f"table {name}", f"\tlineageTag: {guid()}", ""]
    for f, t, k in felder:
        teile.append(spalte(f, t, sort_by=sort.get(f) if name == "dim_datum" else None))
    for f, t in extra_spalten:
        teile.append(spalte(f, t))
    teile.append(berechnet)
    teile += [f"\tpartition {name} = m", "\t\tmode: import", "\t\tsource =", m_block(m), "",
              "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(teile)


def csv_tabelle(name, datei, spalten, typen_m, extra_m=(), extra_spalten=()):
    m = ["let",
         f'    Quelle = Csv.Document(File.Contents(ProjektOrdner & "reports\\{datei}"), [Delimiter=";", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
         "    Kopf = Table.PromoteHeaders(Quelle, [PromoteAllScalars=true]),",
         '    OhneBOM = if Table.ColumnNames(Kopf){0} = "%s" then Kopf else Table.RenameColumns(Kopf, {{Table.ColumnNames(Kopf){0}, "%s"}}),' % (spalten[0][0], spalten[0][0]),
         f'    Typen = Table.TransformColumnTypes(OhneBOM, {{{typen_m}}}, "en-US")']
    letzter = "Typen"
    for schritt in extra_m:
        m[-1] += ","
        m.append("    " + schritt)
        letzter = schritt.split("=")[0].strip()
    m += ["in", f"    {letzter}"]
    teile = [f"table {name}", f"\tlineageTag: {guid()}", ""]
    for f, t in list(spalten) + list(extra_spalten):
        teile.append(spalte(f, t))
    teile += [f"\tpartition {name} = m", "\t\tmode: import", "\t\tsource =", m_block(m), "",
              "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(teile)


# Measures: (Ordner, Name, DAX, Format, Beschreibung) – alle in der Tabelle _Kennzahlen
F_EUR, F_PCT, F_INT, F_DEC = "#,0 €", "0.0 %", "#,0", "#,0.00"
FB = "fact_bonposition"
MEASURES = [
    # --- Basis ---
    ("Basis", "Umsatz netto", f"SUM({FB}[umsatz_netto])", F_EUR, "Summe Nettoumsatz aller Positionen (Stornos heben sich auf)"),
    ("Basis", "Umsatz brutto", f"SUM({FB}[umsatz_brutto])", F_EUR, "Summe Bruttoumsatz"),
    ("Basis", "Rohertrag", f"SUM({FB}[rohertrag])", F_EUR, "Nettoumsatz minus Einstand; Positionen ohne Einstand ohne Wert (A7)"),
    ("Basis", "Umsatz netto mit Einstand", f"CALCULATE([Umsatz netto], NOT ISBLANK({FB}[einstand]))", F_EUR, "Nur Positionen mit bekanntem Einstand – Basis für Margen"),
    ("Basis", "Marge %", "DIVIDE([Rohertrag], [Umsatz netto mit Einstand])", F_PCT, "Rohertrag / Nettoumsatz (nur Positionen mit Einstand)"),
    ("Basis", "Liter", f"SUM({FB}[liter])", F_INT, "Getankte Liter"),
    ("Basis", "Stück", f'CALCULATE(SUM({FB}[menge]), {FB}[Bereich] <> "Kraftstoff")', F_INT, "Verkaufte Stück (Shop und Wäsche)"),
    ("Basis", "Bons", f"CALCULATE(DISTINCTCOUNT({FB}[receipt_id]), dim_bon[ist_storno] = FALSE())", F_INT, "Anzahl Bons ohne Stornos"),
    ("Basis", "Ø Bonwert brutto", "DIVIDE(CALCULATE([Umsatz brutto], dim_bon[ist_storno] = FALSE()), [Bons])", F_DEC, "Bruttoumsatz je Bon ohne Stornos"),
    ("Basis", "Station-Tage", f"CALCULATE(DISTINCTCOUNT({FB}[station_id]), REMOVEFILTERS(dim_stunde), REMOVEFILTERS({FB}[Bereich])) * CALCULATE(DISTINCTCOUNT({FB}[datum]), REMOVEFILTERS(dim_stunde), REMOVEFILTERS({FB}[Bereich]))", F_INT, "Stationen × Tage im Filter – Nenner für Werte je Station und Tag/Stunde"),
    # --- Bereiche ---
    ("Bereiche", "Rohertrag Kraftstoff", f'CALCULATE([Rohertrag], {FB}[Bereich] = "Kraftstoff")', F_EUR, ""),
    ("Bereiche", "Rohertrag Shop", f'CALCULATE([Rohertrag], {FB}[Bereich] = "Shop")', F_EUR, ""),
    ("Bereiche", "Rohertrag Wäsche", f'CALCULATE([Rohertrag], {FB}[Bereich] = "Wäsche")', F_EUR, ""),
    ("Bereiche", "Anteil Rohertrag %", f"DIVIDE([Rohertrag], CALCULATE([Rohertrag], ALLSELECTED({FB}[Bereich])))", F_PCT, "Anteil am Rohertrag der gewählten Bereiche (EK-01)"),
    ("Bereiche", "Shop-Marge %", f'CALCULATE([Marge %], {FB}[Bereich] = "Shop")', F_PCT, "Marge im Shop (EK-20)"),
    # --- EDA / Zeit ---
    ("EDA", "Anteil Bons je Stunde %", "DIVIDE([Bons], CALCULATE([Bons], REMOVEFILTERS(dim_stunde)))", F_PCT, "Verteilung der Bons über den Tag (EK-09, EK-33)"),
    ("EDA", "Rohertrag je Station-Stunde", "DIVIDE([Rohertrag], [Station-Tage])", F_DEC, "Mit Stunde auf der Achse: Ø Rohertrag einer Station in dieser Stunde (EK-33)"),
    ("EDA", "Stück je 1000 Bons", f"DIVIDE([Stück], CALCULATE([Bons], REMOVEFILTERS(dim_produkt), REMOVEFILTERS({FB}[Bereich]))) * 1000", F_DEC, "Absatz bezogen auf alle Bons (EK-18)"),
    ("EDA", "Absatz-Index (Aug = 100)", 'DIVIDE([Stück je 1000 Bons], CALCULATE([Stück je 1000 Bons], REMOVEFILTERS(dim_datum), dim_datum[monat] = "2026-08")) * 100', "0", "Saisonprofile je Kategorie (EK-21, EK-26)"),
    ("EDA", "Ø Temperatur", "AVERAGE(fact_wetter[temperatur_c])", "0.0", "Ø Temperatur °C"),
    # --- Kraftstoff ---
    ("Kraftstoff", "Marge je Liter (ct)", "DIVIDE([Rohertrag Kraftstoff], [Liter]) * 100", "0.00", "Rohertrag je Liter in Cent (EK-14–EK-16)"),
    ("Kraftstoff", "Ø Verkaufspreis je Liter netto", f'DIVIDE(CALCULATE([Umsatz netto], {FB}[Bereich] = "Kraftstoff"), [Liter])', "0.000", "EK-15"),
    ("Kraftstoff", "Ø Einstand je Liter", f'DIVIDE(CALCULATE(SUM({FB}[einstand]), {FB}[Bereich] = "Kraftstoff"), [Liter])', "0.000", "Einstand Variante B (A4), EK-15"),
    # --- Shop ---
    ("Shop", "Ø Einkaufspreis je Einheit", "DIVIDE(SUM(fact_lieferposition[warenwert_netto]), SUM(fact_lieferposition[menge_geliefert]))", "0.000", "Netto-Einkaufswert je gelieferte Einheit"),
    ("Shop", "Einkaufspreis-Index (Aug = 100)", 'AVERAGEX(VALUES(dim_produkt[product_id]), DIVIDE([Ø Einkaufspreis je Einheit], CALCULATE([Ø Einkaufspreis je Einheit], REMOVEFILTERS(dim_datum), dim_datum[monat] = "2026-08")) * 100)', "0.0", "Ø Index je Produkt, Bestellmonat (EK-17)"),
    ("Shop", "Ø Verkaufspreis je Stück", f"DIVIDE(SUM({FB}[umsatz_brutto]), SUM({FB}[menge]))", "0.00", "Bruttopreis je Stück"),
    ("Shop", "Verkaufspreis-Index (Aug = 100)", 'AVERAGEX(VALUES(dim_produkt[product_id]), DIVIDE([Ø Verkaufspreis je Stück], CALCULATE([Ø Verkaufspreis je Stück], REMOVEFILTERS(dim_datum), dim_datum[monat] = "2026-08")) * 100)', "0.0", "Ø Index je Produkt (EK-17)"),
    ("Shop", "Nachlass netto", f"DIVIDE(SUM({FB}[nachlass_implizit]), 1.19)", F_EUR, "Versteckte Nachlässe, netto (EK-19, P7)"),
    ("Shop", "Nachlass % Shop-Rohertrag", "DIVIDE([Nachlass netto], [Rohertrag Shop])", F_PCT, "EK-19"),
    ("Shop", "Shopquote Tankkunden %", "DIVIDE(CALCULATE([Bons], dim_bon[hat_kraftstoff] = TRUE(), dim_bon[hat_shop] = TRUE()), CALCULATE([Bons], dim_bon[hat_kraftstoff] = TRUE()))", F_PCT, "Anteil Tankbons mit Shopkauf (EK-22)"),
    ("Shop", "Anteil App-Bons %", "DIVIDE(CALCULATE([Bons], NOT ISBLANK(dim_bon[app_customer_id])), [Bons])", F_PCT, ""),
    ("Shop", "App-Kunden ohne Kauf", "COUNTROWS(dim_app_kunde) - CALCULATE(DISTINCTCOUNT(dim_bon[app_customer_id]), dim_bon[ist_storno] = FALSE(), NOT ISBLANK(dim_bon[app_customer_id]))", F_INT, "Registriert, aber kein Bon im Zeitraum (EK-24, P12)"),
    # --- Aktionen / Wäsche ---
    ("Aktionen", "Aktionspositionen", f"CALCULATE(COUNTROWS({FB}), NOT ISBLANK({FB}[promotion_id]))", F_INT, "Positionen mit Aktionskennzeichen (EK-25)"),
    ("Wäsche", "Wäschen", f'CALCULATE(SUM({FB}[menge]), {FB}[Bereich] = "Wäsche")', F_INT, ""),
    ("Wäsche", "Wäschen je Station-Tag", "DIVIDE([Wäschen], [Station-Tage])", "0.00", "EK-35"),
    ("Wäsche", "Rohertrag je Wäsche", "DIVIDE([Rohertrag Wäsche], [Wäschen])", "0.00", "EK-35"),
    ("Wäsche", "Premium-Anteil Wäsche %", 'DIVIDE(CALCULATE([Wäschen], dim_produkt[product_name] = "Wash Premium"), [Wäschen])', F_PCT, "EK-28"),
    ("Fläche", "Shop-Rohertrag je Station (Jahr)", f"DIVIDE([Rohertrag Shop], DISTINCTCOUNT({FB}[station_id])) * DIVIDE(365, DISTINCTCOUNT({FB}[datum]))", F_EUR, "Hochgerechnet auf 365 Tage (EK-36)"),
    ("Fläche", "Shop-Rohertrag je m² (Jahr)", f"DIVIDE([Rohertrag Shop] * DIVIDE(365, DISTINCTCOUNT({FB}[datum])), SUM(dim_station[shop_size_sqm]))", F_EUR, "EK-36, P16"),
    # --- Beschaffung ---
    ("Beschaffung", "Menge bestellt", "SUM(fact_lieferposition[menge_bestellt])", F_INT, ""),
    ("Beschaffung", "Menge geliefert", "SUM(fact_lieferposition[menge_geliefert])", F_INT, ""),
    ("Beschaffung", "Fehlmenge", "[Menge bestellt] - [Menge geliefert]", F_INT, ""),
    ("Beschaffung", "Lieferquote %", "DIVIDE([Menge geliefert], [Menge bestellt])", "0.00 %", "EK-30"),
    ("Beschaffung", "Frachtanteil %", "DIVIDE(SUM(fact_lieferposition[fracht]), SUM(fact_lieferposition[warenwert_netto]))", "0.00 %", "EK-30"),
    ("Beschaffung", "Ø Lieferzeit (Tage)", "AVERAGE(dim_lieferung[lieferzeit_tage])", "0.00", "EK-30"),
    ("Beschaffung", "Rohertrag je Stück", f"DIVIDE([Rohertrag], CALCULATE(SUM({FB}[menge]), NOT ISBLANK({FB}[einstand])))", "0.00", ""),
    ("Beschaffung", "Entgangener Rohertrag (100 %)", "SUMX(VALUES(dim_produkt[product_id]), [Fehlmenge] * [Rohertrag je Stück])", F_EUR, "Fehlmenge × Rohertrag je Stück, wenn jede Fehlmenge ein verlorener Verkauf wäre (EK-31, A12)"),
    # --- Datenqualität ---
    ("Datenqualität", "Anzahl Prüfungen", "COUNTROWS(befunde)", F_INT, "Prüfungen aus 06_datenqualitaet"),
    ("Datenqualität", "Prüfungen mit Befund", "CALCULATE(COUNTROWS(befunde), befunde[anzahl] > 0)", F_INT, ""),
    ("Datenqualität", "Anteil betroffen", "VAR a = SUM(befunde[anzahl]) RETURN IF(a > 0, DIVIDE(a, SUM(befunde[basis])))", "0.00 %", "Leer bei 0 – blendet Prüfungen ohne Befund in Tabellen aus"),
    ("Datenqualität", "Anzahl Erkenntnisse", "COUNTROWS(erkenntnisse)", F_INT, ""),
]
# Je Notebook ein Measure, das nur dessen Erkenntnisse zeigt (Tabellen blenden leere Zeilen aus)
for nb in ["09", "10", "11", "12", "13", "14"]:
    MEASURES.append(("Erkenntnisse", f"Ergebnis NB{nb}",
                     f'IF(MAX(erkenntnisse[notebook]) = "{nb}", MAX(erkenntnisse[ergebnis]))', "", f"Ergebnis der Hypothese, nur Erkenntnisse aus Notebook {nb}"))


def measure_tabelle():
    t = [f"table {MASS}", f"\tlineageTag: {guid()}", ""]
    for ordner, name, dax, fmt, beschr in MEASURES:
        if beschr:
            t.append(f"\t/// {beschr}")
        t.append(f"\tmeasure '{name}' = {dax}")
        if fmt:
            t.append(f"\t\tformatString: {fmt}")
        t += [f"\t\tdisplayFolder: {ordner}", f"\t\tlineageTag: {guid()}", ""]
    t += ["\tcolumn Value", "\t\tisHidden", "\t\tformatString: 0", f"\t\tlineageTag: {guid()}",
          "\t\tsummarizeBy: none", "\t\tisNameInferred", "\t\tsourceColumn: [Value]", "",
          f"\tpartition {MASS} = calculated", "\t\tmode: import", "\t\tsource = {0}", ""]
    return "\n".join(t)


def modell_erzeugen():
    d = SM / "definition"
    schreibe(d / "database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
    # Pfad auf dem Windows-Rechner (Skript kann auch in einer Linux-Umgebung laufen)
    projekt = (str(ROOT) + "\\") if os.name == "nt" else PROJEKT_WINDOWS
    schreibe(d / "expressions.tmdl",
             f'/// Projektordner mit data\\model und reports – bei anderem Pfad hier oder in Power Query (Parameter) ändern\n'
             f'expression ProjektOrdner = "{projekt}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
             f"\tlineageTag: {guid()}\n\n\tannotation PBI_ResultType = Text\n")

    tabellen = {}
    for name, felder in MODELL.items():
        ftyp = [(f, t, k) for f, t, k in felder]
        extra_m, extra_sp, berechnet = None, (), ""
        if name == "dim_datum":
            extra_m = ['OhneTag = Table.RemoveColumns(Typen, {"wochentag"})',
                       'NameDe = Table.AddColumn(OhneTag, "wochentag", each Date.DayOfWeekName([datum], "de-DE"), type text)',
                       'NrDe = Table.AddColumn(NameDe, "wochentag_nr", each Date.DayOfWeek([datum], Day.Monday) + 1, Int64.Type)']
            extra_sp = [("wochentag_nr", "int")]
        if name == "dim_station":
            extra_m = ['Waschanlage = Table.ReplaceValue(Typen, null, "keine Anlage", Replacer.ReplaceValue, {"carwash_type"})',
                       'WaschLeer = Table.ReplaceValue(Waschanlage, "", "keine Anlage", Replacer.ReplaceValue, {"carwash_type"})']
        if name == FB:
            berechnet = "\n".join([
                "\t/// Kraftstoff / Shop / Wäsche je Position (Wäsche über Produktkategorie Car wash)",
                f'\tcolumn Bereich = IF({FB}[ist_kraftstoff], "Kraftstoff", IF(RELATED(dim_produkt[product_category]) = "Car wash", "Wäsche", "Shop"))',
                "\t\tdataType: string", f"\t\tlineageTag: {guid()}", "\t\tsummarizeBy: none", "",
                "\t\tannotation SummarizationSetBy = Automatic", ""])
        tabellen[name] = parquet_tabelle(name, ftyp, extra_m, extra_sp, berechnet)

    tabellen["befunde"] = csv_tabelle(
        "befunde", "befunde.csv",
        [("pruefung", "string"), ("tabelle", "string"), ("anzahl", "int"), ("basis", "int"), ("anteil", "float"), ("beschreibung", "string")],
        '{"pruefung", type text}, {"tabelle", type text}, {"anzahl", Int64.Type}, {"basis", Int64.Type}, {"anteil", type number}, {"beschreibung", type text}',
        extra_m=['Art = Table.AddColumn(Typen, "pruefart", each let b = Text.Start([pruefung], 1) in '
                 'if b = "V" then "Vollständigkeit" else if b = "U" then "Eindeutigkeit" else if b = "W" then "Wertebereiche" '
                 'else if b = "K" then "Konsistenz" else if b = "R" then "Referenzen" else if b = "H" then "Kopf/Zeilen" '
                 'else if b = "Z" then "Zeit/Abdeckung" else if b = "C" then "Kontrollquelle" else "Sonstige", type text)'],
        extra_spalten=[("pruefart", "string")])
    tabellen["erkenntnisse"] = csv_tabelle(
        "erkenntnisse", "erkenntnisse.csv",
        [(c, "string") for c in ["nr", "notebook", "ergebnis", "titel", "hypothese", "erkenntnis", "bedeutung"]],
        ", ".join('{"%s", type text}' % c for c in ["nr", "notebook", "ergebnis", "titel", "hypothese", "erkenntnis", "bedeutung"]))
    tabellen[MASS] = measure_tabelle()
    for name, text in tabellen.items():
        schreibe(d / "tables" / f"{name}.tmdl", text)

    # Beziehungen: in TMDL zeigt fromColumn auf die n-Seite (Fakt/Kind), toColumn auf die 1-Seite (Dimension)
    rel = []
    for eltern, kind, feld, _ in BEZIEHUNGEN:
        rel.append(f"relationship {guid()}\n\tfromColumn: {kind}.{feld}\n\ttoColumn: {eltern}.{feld}\n")
    schreibe(d / "relationships.tmdl", "\n".join(rel))

    refs = "\n".join(f"ref table {n}" for n in tabellen)
    order = json.dumps(list(tabellen), ensure_ascii=False)
    schreibe(d / "model.tmdl",
             "model Model\n\tculture: de-DE\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
             "\tdiscourageImplicitMeasures\n\tsourceQueryCulture: de-DE\n\tdataAccessOptions\n"
             "\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
             f"annotation PBI_QueryOrder = {order}\n\n{refs}\n")
    schreibe_json(SM / "definition.pbism", {"version": "4.1", "settings": {}})
    schreibe_json(SM / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": NAME}, "config": {"version": "2.0", "logicalId": guid()}})


# ---------------------------------------------------------------------------
# 3) Report (PBIR): Seiten und Visuals
# ---------------------------------------------------------------------------
VIS_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.5.0/schema.json"
FARBE = "#E30613"   # Akzentfarbe Titel


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def feld(ref):
    """ref = 'Tabelle.Spalte' (Spalte) oder 'M:Measure' (Measure aus _Kennzahlen)."""
    if ref.startswith("M:"):
        name = ref[2:]
        return {"Measure": {"Expression": {"SourceRef": {"Entity": MASS}}, "Property": name}}, f"{MASS}.{name}", name
    tab, sp = ref.split(".", 1)
    return {"Column": {"Expression": {"SourceRef": {"Entity": tab}}, "Property": sp}}, ref, sp


def projektion(ref):
    f, qref, native = feld(ref)
    return {"field": f, "queryRef": qref, "nativeQueryRef": native, "active": True}


def visual(typ, titel, pos, rollen, sort=None, objekte=None):
    """rollen: {"Category": [refs], "Y": [refs], ...}; sort: (ref, 'Ascending'|'Descending')."""
    query = {"queryState": {r: {"projections": [projektion(x) for x in refs]} for r, refs in rollen.items()}}
    if sort:
        query["sortDefinition"] = {"sort": [{"field": feld(sort[0])[0], "direction": sort[1]}], "isDefaultSort": True}
    v = {"visualType": typ, "query": query,
         "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{titel}'")}}]},
         "drillFilterOtherVisuals": True}
    if objekte:
        v["objects"] = objekte
    x, y, w, h = pos
    return {"$schema": VIS_SCHEMA, "name": uuid.uuid4().hex[:20],
            "position": {"x": x, "y": y, "z": 0, "height": h, "width": w, "tabOrder": 0}, "visual": v}


def textbox(text, pos, groesse="20pt", farbe=FARBE, fett=True):
    x, y, w, h = pos
    stil = {"fontSize": groesse, "color": farbe}
    if fett:
        stil["fontWeight"] = "bold"
    return {"$schema": VIS_SCHEMA, "name": uuid.uuid4().hex[:20],
            "position": {"x": x, "y": y, "z": 0, "height": h, "width": w, "tabOrder": 0},
            "visual": {"visualType": "textbox",
                       "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": text, "textStyle": stil}]}]}}]},
                       "visualContainerObjects": {"background": [{"properties": {"show": lit("false")}}],
                                                  "border": [{"properties": {"show": lit("false")}}]},
                       "drillFilterOtherVisuals": True}}


def kopf(titel, untertitel):
    return [textbox(titel, (20, 8, 1240, 40)),
            textbox(untertitel, (20, 46, 1240, 28), groesse="11pt", farbe="#505050", fett=False)]


def karte(m, titel, pos):
    return visual("card", titel, pos, {"Values": [f"M:{m}"]})


def ek_tabelle(nb, pos):
    return visual("tableEx", f"Erkenntnisse Notebook {nb} (Hypothese → Ergebnis)", pos,
                  {"Values": ["erkenntnisse.nr", "erkenntnisse.titel", "erkenntnisse.hypothese", f"M:Ergebnis NB{nb}"]},
                  sort=("erkenntnisse.nr", "Ascending"))


A = "Ascending"
SEITEN = [
    ("Datenqualität", "Datenqualität: 115 Prüfungen auf den vollständigen Daten (06_datenqualitaet)", [
        karte("Anzahl Prüfungen", "Prüfungen", (20, 85, 200, 110)),
        karte("Prüfungen mit Befund", "Prüfungen mit Befund", (230, 85, 200, 110)),
        visual("slicer", "Prüfart", (440, 85, 820, 110), {"Values": ["befunde.pruefart"]},
               objekte={"data": [{"properties": {"mode": lit("'Basic'")}}],
                        "general": [{"properties": {"orientation": lit("'Horizontal'")}}]}),
        visual("clusteredBarChart", "Prüfungen und Befunde je Prüfart", (20, 205, 420, 500),
               {"Category": ["befunde.pruefart"], "Y": ["M:Anzahl Prüfungen", "M:Prüfungen mit Befund"]}),
        visual("tableEx", "Prüfungen mit Befund (Anteil betroffener Zeilen)", (450, 205, 810, 500),
               {"Values": ["befunde.pruefung", "befunde.tabelle", "befunde.beschreibung", "M:Anteil betroffen"]},
               sort=("befunde.pruefung", A)),
    ]),
    ("EDA Überblick", "EDA: Bereiche, Tagesverlauf, Wochentag, Stationstyp (09_eda)", [
        karte("Umsatz netto", "Umsatz netto", (20, 85, 240, 100)),
        karte("Rohertrag", "Rohertrag", (270, 85, 240, 100)),
        karte("Marge %", "Marge", (520, 85, 240, 100)),
        karte("Bons", "Bons", (770, 85, 240, 100)),
        karte("Liter", "Liter", (1020, 85, 240, 100)),
        visual("columnChart", "Rohertrag je Bereich (EK-01)", (20, 195, 400, 250),
               {"Category": ["fact_bonposition.Bereich"], "Y": ["M:Rohertrag"]}),
        visual("columnChart", "Anteil Bons je Stunde – Glocke um 14 Uhr, Sprung um 23 Uhr (EK-09)", (430, 195, 830, 250),
               {"Category": ["dim_stunde.stunde"], "Y": ["M:Anteil Bons je Stunde %"]}, sort=("dim_stunde.stunde", A)),
        visual("columnChart", "Bons je Wochentag – kein Wochenrhythmus (EK-09)", (20, 455, 400, 250),
               {"Category": ["dim_datum.wochentag"], "Y": ["M:Bons"]}, sort=("dim_datum.wochentag", A)),
        visual("columnChart", "Ø Bonwert je Stationstyp – Stationen gleich (EK-05)", (430, 455, 410, 250),
               {"Category": ["dim_station.station_type"], "Y": ["M:Ø Bonwert brutto"]}),
        visual("slicer", "Monat", (850, 455, 410, 250), {"Values": ["dim_datum.monat"]}),
    ]),
    ("EDA Sortiment", "EDA: Saisonprofile je Kategorie, Temperatur, Marge je Warengruppe (09_eda, EK-18, EK-21)", [
        visual("pivotTable", "Absatz-Index je Kategorie und Monat (Aug = 100) – drei feste Saisonprofile", (20, 85, 620, 400),
               {"Rows": ["dim_produkt.product_category"], "Columns": ["dim_datum.monat"], "Values": ["M:Absatz-Index (Aug = 100)"]}),
        visual("columnChart", "Ø Temperatur je Monat", (650, 85, 300, 200),
               {"Category": ["dim_datum.monat"], "Y": ["M:Ø Temperatur"]}, sort=("dim_datum.monat", A)),
        visual("barChart", "Marge je Warengruppe (EK-20)", (960, 85, 300, 400),
               {"Category": ["dim_produkt.product_group"], "Y": ["M:Marge %"]}),
        visual("lineChart", "Stück je 1000 Bons je Warengruppe und Monat (EK-18)", (650, 295, 300, 190),
               {"Category": ["dim_datum.monat"], "Series": ["dim_produkt.product_group"], "Y": ["M:Stück je 1000 Bons"]},
               sort=("dim_datum.monat", A)),
        ek_tabelle("09", (20, 495, 1240, 215)),
    ]),
    ("Kraftstoff", "Kraftstoff: Preise konstant, Einstand zufällig, Marge in % je Sorte gleich (10_analyse_kraftstoff)", [
        karte("Liter", "Liter", (20, 85, 200, 100)),
        karte("Marge je Liter (ct)", "Marge je Liter (ct)", (230, 85, 200, 100)),
        karte("Rohertrag Kraftstoff", "Rohertrag Kraftstoff", (440, 85, 200, 100)),
        visual("lineChart", "Ø Verkaufspreis vs. Einstand je Liter (netto) – keine Kostenweitergabe (EK-15)", (650, 85, 610, 250),
               {"Category": ["dim_datum.datum"], "Y": ["M:Ø Verkaufspreis je Liter netto", "M:Ø Einstand je Liter"]},
               sort=("dim_datum.datum", A)),
        visual("columnChart", "Marge je Liter je Stunde – kein 12-Uhr-Effekt (EK-14)", (20, 195, 620, 140),
               {"Category": ["dim_stunde.stunde"], "Y": ["M:Marge je Liter (ct)"]}, sort=("dim_stunde.stunde", A)),
        visual("barChart", "Marge je Liter je Sorte (EK-16)", (20, 345, 400, 150),
               {"Category": ["dim_produkt.product_category"], "Y": ["M:Marge je Liter (ct)"]}),
        visual("barChart", "Marge je Liter je Region (EK-06)", (430, 345, 400, 150),
               {"Category": ["dim_station.region_code"], "Y": ["M:Marge je Liter (ct)"]}),
        visual("barChart", "Marge % je Sorte (EK-16)", (840, 345, 420, 150),
               {"Category": ["dim_produkt.product_category"], "Y": ["M:Marge %"]}),
        ek_tabelle("10", (20, 505, 1240, 205)),
    ]),
    ("Shop", "Shop: Getränke-Einkauf +10 % ab Oktober, Nachlässe, Shopquote, App-Kunden (11_analyse_shop)", [
        visual("pivotTable", "Einkaufspreis-Index je Warengruppe (Aug = 100, EK-17)", (20, 85, 410, 210),
               {"Rows": ["dim_produkt.product_group"], "Columns": ["dim_datum.monat"], "Values": ["M:Einkaufspreis-Index (Aug = 100)"]}),
        visual("pivotTable", "Verkaufspreis-Index je Warengruppe (Aug = 100, EK-17)", (440, 85, 410, 210),
               {"Rows": ["dim_produkt.product_group"], "Columns": ["dim_datum.monat"], "Values": ["M:Verkaufspreis-Index (Aug = 100)"]}),
        visual("lineChart", "Shop-Marge je Warengruppe und Monat (EK-17)", (860, 85, 400, 210),
               {"Category": ["dim_datum.monat"], "Series": ["dim_produkt.product_group"], "Y": ["M:Marge %"]}, sort=("dim_datum.monat", A)),
        karte("Nachlass netto", "Versteckte Nachlässe netto (EK-19)", (20, 305, 300, 95)),
        karte("Shopquote Tankkunden %", "Shopquote Tankkunden (EK-22)", (330, 305, 300, 95)),
        karte("App-Kunden ohne Kauf", "App-Kunden ohne Kauf (EK-24)", (640, 305, 300, 95)),
        visual("columnChart", "Shopquote je Zahlungsart (EK-22)", (950, 305, 310, 190),
               {"Category": ["dim_bon.zahlungsart"], "Y": ["M:Shopquote Tankkunden %"]}),
        visual("columnChart", "Nachlass netto je Monat (EK-19)", (20, 405, 920, 90),
               {"Category": ["dim_datum.monat"], "Y": ["M:Nachlass netto"]}, sort=("dim_datum.monat", A)),
        ek_tabelle("11", (20, 505, 1240, 205)),
    ]),
    ("Aktionen", "Aktionen: Kennzeichen, Saisonprofile, Wäsche-Upsell – keine messbare Wirkung (12_analyse_aktionen)", [
        visual("columnChart", "Positionen mit Aktionskennzeichen je Tag (EK-25)", (20, 85, 620, 200),
               {"Category": ["dim_datum.datum"], "Series": ["dim_aktion.promotion_name"], "Y": ["M:Aktionspositionen"]},
               sort=("dim_datum.datum", A)),
        visual("columnChart", "Premium-Anteil Wäsche je Monat – PROMO02 im Oktober (EK-28)", (650, 85, 300, 200),
               {"Category": ["dim_datum.monat"], "Y": ["M:Premium-Anteil Wäsche %"]}, sort=("dim_datum.monat", A)),
        visual("columnChart", "Wäschen je Station-Tag je Monat (EK-28)", (960, 85, 300, 200),
               {"Category": ["dim_datum.monat"], "Y": ["M:Wäschen je Station-Tag"]}, sort=("dim_datum.monat", A)),
        visual("pivotTable", "Absatz-Index je Kategorie (Aug = 100) – Kaffee/Sandwiches im Aktionsmonat Sep = Okt (EK-26)", (20, 295, 1240, 200),
               {"Rows": ["dim_produkt.product_category"], "Columns": ["dim_datum.monat"], "Values": ["M:Absatz-Index (Aug = 100)"]}),
        ek_tabelle("12", (20, 505, 1240, 205)),
    ]),
    ("Beschaffung", "Beschaffung: Partner gleich, Fehlmengen gering, keine Ladenhüter (13_analyse_beschaffung)", [
        karte("Lieferquote %", "Lieferquote", (20, 85, 200, 95)),
        karte("Frachtanteil %", "Frachtanteil", (230, 85, 200, 95)),
        karte("Ø Lieferzeit (Tage)", "Ø Lieferzeit (Tage)", (440, 85, 200, 95)),
        karte("Entgangener Rohertrag (100 %)", "Entgangener Rohertrag, Obergrenze", (650, 85, 300, 95)),
        visual("columnChart", "Lieferquote je Distributor (EK-30)", (20, 190, 400, 305),
               {"Category": ["dim_distributor.distributor_name"], "Y": ["M:Lieferquote %"]}),
        visual("barChart", "Fehlmenge je Warengruppe (Stück)", (430, 190, 400, 305),
               {"Category": ["dim_produkt.product_group"], "Y": ["M:Fehlmenge"]}),
        visual("barChart", "Entgangener Rohertrag je Warengruppe – Tabak vorn (EK-31)", (840, 190, 420, 305),
               {"Category": ["dim_produkt.product_group"], "Y": ["M:Entgangener Rohertrag (100 %)"]}),
        ek_tabelle("13", (20, 505, 1240, 205)),
    ]),
    ("Öffnungszeiten", "Öffnungszeiten: Rohertrag je Station-Stunde, 23-Uhr-Sprung (14_analyse_oeffnung_waesche)", [
        visual("columnChart", "Rohertrag je Station und Stunde nach Bereich (EK-33)", (20, 85, 820, 410),
               {"Category": ["dim_stunde.stunde"], "Series": ["fact_bonposition.Bereich"], "Y": ["M:Rohertrag je Station-Stunde"]},
               sort=("dim_stunde.stunde", A)),
        visual("lineChart", "Anteil Bons je Stunde nach Öffnungsmodell – deckungsgleich (EK-33)", (850, 85, 410, 410),
               {"Category": ["dim_stunde.stunde"], "Series": ["dim_station.opening_model"], "Y": ["M:Anteil Bons je Stunde %"]},
               sort=("dim_stunde.stunde", A)),
        ek_tabelle("14", (20, 505, 1240, 205)),
    ]),
    ("Wäsche und Fläche", "Wäsche und Shopfläche (14_analyse_oeffnung_waesche, EK-35, EK-36)", [
        visual("columnChart", "Wäschen je Station-Tag nach Anlagentyp (EK-35)", (20, 85, 400, 300),
               {"Category": ["dim_station.carwash_type"], "Y": ["M:Wäschen je Station-Tag"]}),
        visual("columnChart", "Rohertrag je Wäsche nach Programm (EK-35)", (430, 85, 400, 300),
               {"Category": ["dim_produkt.product_name"], "Y": ["M:Rohertrag je Wäsche"]}),
        visual("columnChart", "Shop-Rohertrag je Station und Jahr nach Fläche (EK-36)", (840, 85, 420, 300),
               {"Category": ["dim_station.shop_size_sqm"], "Y": ["M:Shop-Rohertrag je Station (Jahr)"]}, sort=("dim_station.shop_size_sqm", A)),
        visual("columnChart", "Shop-Rohertrag je m² und Jahr nach Fläche (EK-36)", (20, 395, 1240, 315),
               {"Category": ["dim_station.shop_size_sqm"], "Y": ["M:Shop-Rohertrag je m² (Jahr)"]}, sort=("dim_station.shop_size_sqm", A)),
    ]),
]


def report_erzeugen():
    d = RP / "definition"
    schreibe_json(d / "version.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0"})
    schreibe_json(d / "report.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/1.2.0/schema.json",
        "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.61", "type": "SharedResources"}},
        "layoutOptimization": "None",
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                              "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    namen = []
    for i, (anzeige, untertitel, visuals) in enumerate(SEITEN):
        pid = f"seite{i + 1:02d}"
        namen.append(pid)
        schreibe_json(d / "pages" / pid / "page.json", {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.3.0/schema.json",
            "name": pid, "displayName": anzeige, "displayOption": "FitToPage", "height": 720, "width": 1280})
        for v in kopf(anzeige, untertitel) + visuals:
            schreibe_json(d / "pages" / pid / "visuals" / v["name"] / "visual.json", v)
    schreibe_json(d / "pages" / "pages.json", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": namen, "activePageName": namen[0]})
    schreibe_json(RP / "definition.pbir", {"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
    schreibe_json(RP / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": NAME}, "config": {"version": "2.0", "logicalId": guid()}})
    # Basis-Theme von Power BI (liegt neben dem Skript, wird nur kopiert)
    theme = Path(__file__).resolve().parent / "pbip_vorlage" / "CY24SU10.json"
    ziel = RP / "StaticResources" / "SharedResources" / "BaseThemes" / "CY24SU10.json"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(theme, ziel)
    schreibe_json(OUT / f"{NAME}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
                                          "settings": {"enableAutoRecovery": True}})
    schreibe(OUT / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")


if __name__ == "__main__":
    n = erkenntnisse_exportieren()
    if SM.exists():
        shutil.rmtree(SM / "definition", ignore_errors=True)   # Modell neu erzeugen (Report-/Modell-Ordner sonst behalten)
    if (RP / "definition").exists():
        shutil.rmtree(RP / "definition")
    modell_erzeugen()
    report_erzeugen()
    print(f"Erkenntnisse: {n} | Tabellen: {len(MODELL) + 3} | Measures: {len(MEASURES)} | Seiten: {len(SEITEN)}")
    print("Projekt:", OUT / f"{NAME}.pbip")
