"""Zentrale Beschreibung des Datenmodells (Sternschema).

Wird von 07_datenmodell (Grafiken) und 08_modell_features (Aufbau der Tabellen) importiert,
damit Diagramm und erzeugte Tabellen immer übereinstimmen.
"""

# Zielmodell: Tabelle → Liste von (Feld, Typ, Schlüssel); Schlüssel: "PK" = Primärschlüssel, "FK" = Fremdschlüssel
MODELL = {
    # --- Fakten ---
    "fact_bonposition": [("receipt_id", "string", "FK"), ("line_number", "int", ""),
        ("station_id", "string", "FK"), ("datum", "date", "FK"), ("stunde", "int", "FK"),
        ("zeitstempel", "datetime", ""),     # Original-Zeitstempel sekundengenau (transaction_timestamp)
        ("product_id", "string", "FK"), ("promotion_id", "string", "FK"),
        ("menge", "float", ""), ("liter", "float", ""), ("umsatz_brutto", "float", ""),
        ("umsatz_netto", "float", ""), ("nachlass_implizit", "float", ""), ("einstand", "float", ""),
        ("rohertrag", "float", ""), ("ist_kraftstoff", "bool", ""), ("produkt_zugeordnet", "bool", "")],
    "fact_lieferposition": [("delivery_id", "string", "FK"), ("delivery_line_number", "int", ""),
        ("station_id", "string", "FK"), ("datum", "date", "FK"), ("product_id", "string", "FK"),
        ("menge_bestellt", "float", ""), ("menge_geliefert", "float", ""), ("warenwert_netto", "float", ""),
        ("fracht", "float", ""), ("einstand_inkl_fracht", "float", ""), ("produkt_zugeordnet", "bool", "")],
    "fact_wetter": [("station_id", "string", "FK"), ("datum", "date", "FK"), ("stunde", "int", "FK"),
        ("temperatur_c", "float", ""), ("niederschlag_mm", "float", ""), ("sonnenminuten", "float", ""),
        ("bewoelkung_prozent", "float", ""), ("wetterlage", "string", "")],
    # --- Kopfdaten als Dimension ---
    "dim_bon": [("receipt_id", "string", "PK"), ("app_customer_id", "string", "FK"),
        ("zahlungsart", "string", ""), ("terminal", "string", ""), ("ist_storno", "bool", ""),
        ("hat_kraftstoff", "bool", ""), ("hat_shop", "bool", ""), ("anzahl_positionen", "int", "")],
    "dim_lieferung": [("delivery_id", "string", "PK"), ("supplier_id", "string", "FK"),
        ("distributor_id", "string", "FK"), ("bestelldatum", "date", ""), ("lieferdatum", "date", ""),
        ("rechnungsdatum", "date", ""), ("status", "string", ""), ("lieferzeit_tage", "int", "")],
    # --- Stammdaten-Dimensionen ---
    "dim_station": [("station_id", "string", "PK"), ("region_code", "string", ""), ("state", "string", ""),
        ("station_type", "string", ""), ("shop_size_sqm", "int", ""), ("number_of_fuel_pumps", "int", ""),
        ("carwash_available", "bool", ""), ("carwash_type", "string", ""), ("gastro_available", "bool", ""),
        ("opening_model", "string", "")],
    "dim_produkt": [("product_id", "string", "PK"), ("product_name", "string", ""),
        ("product_group", "string", ""), ("product_category", "string", ""),
        ("product_subcategory", "string", ""), ("brand_type", "string", ""), ("uvp", "float", "")],
    "dim_aktion": [("promotion_id", "string", "PK"), ("promotion_name", "string", ""),
        ("promotion_type", "string", ""), ("valid_from", "date", ""), ("valid_to", "date", "")],
    "dim_app_kunde": [("app_customer_id", "string", "PK"), ("registration_date", "date", ""),
        ("home_region", "string", ""), ("value_segment", "string", "")],
    "dim_lieferant": [("supplier_id", "string", "PK"), ("supplier_type", "string", ""),
        ("unknown_supplier_flag", "bool", "")],
    "dim_distributor": [("distributor_id", "string", "PK"), ("distributor_name", "string", "")],
    # --- neu erzeugte Dimensionen ---
    "dim_datum": [("datum", "date", "PK"), ("monat", "string", ""), ("kw", "int", ""),
        ("wochentag", "string", ""), ("wochenende", "bool", "")],
    "dim_stunde": [("stunde", "int", "PK"), ("tageszeit", "string", "")],
}

# Beziehungen: (Eltern/Dimension, Kind, Schlüsselfeld, optional?)
# optional=True: viele Kind-Zeilen haben keinen Wert (z. B. nur wenige Positionen mit Aktion)
BEZIEHUNGEN = [
    ("dim_station", "fact_bonposition", "station_id", False),
    ("dim_datum", "fact_bonposition", "datum", False),
    ("dim_stunde", "fact_bonposition", "stunde", False),
    ("dim_produkt", "fact_bonposition", "product_id", False),
    ("dim_aktion", "fact_bonposition", "promotion_id", True),
    ("dim_bon", "fact_bonposition", "receipt_id", False),
    ("dim_app_kunde", "dim_bon", "app_customer_id", True),
    ("dim_station", "fact_lieferposition", "station_id", False),
    ("dim_datum", "fact_lieferposition", "datum", False),           # Datum = Bestelldatum (Annahme A5)
    ("dim_produkt", "fact_lieferposition", "product_id", False),
    ("dim_lieferung", "fact_lieferposition", "delivery_id", False),
    ("dim_lieferant", "dim_lieferung", "supplier_id", False),
    ("dim_distributor", "dim_lieferung", "distributor_id", False),
    ("dim_station", "fact_wetter", "station_id", False),
    ("dim_datum", "fact_wetter", "datum", False),
    ("dim_stunde", "fact_wetter", "stunde", False),
]
