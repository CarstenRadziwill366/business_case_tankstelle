# Datenqualität – Zusammenfassung

**Datenbasis:** 14 Tabellen, August–November 2026, 60 Stationen (je 20 in Schleswig-Holstein, Berlin, NRW),
1,2 Mio. Bons mit 2,87 Mio. Bonpositionen, 7.491 Lieferungen, stündliche Wetterdaten.
**Vorgehen:** Prüfung per Code auf den vollständigen Daten (Notebook `06_datenqualitaet`, 115 Einzelprüfungen in
`reports/befunde.csv`); weitere Befunde beim Erstellen der Features (`08_modell_features`). Die Originaldaten wurden nicht verändert.

## Was sauber ist
- Alle Werte passen zu ihrem Datentyp – *alle 14 Tabellen, alle Spalten*
- Keine doppelten IDs oder kopierten Zeilen – *alle 14 Tabellen, jeweils fachlicher Schlüssel (z. B. pos_receipt_line: receipt_id + line_number)*
- Alle Schlüssel existieren im Stamm – *station_id, product_id, supplier_id, distributor_id, app_customer_id, promotion_id aus Bewegungsdaten gegen station_master, product_master, supplier_master, distributor_master, app_customer_master, promotion_master*
- Lückenlos über die Zeit – *pos_receipt_header (station_id, business_date), weather_hourly (station_id, weather_timestamp), fuel_daily_cost_reference (business_date, fuel_product_id, region_code)*
- Bonkopf und Bonpositionen passen zusammen – *pos_receipt_header.gross_receipt_value = Summe pos_receipt_line.line_value_gross; station_id und transaction_timestamp gleich*
- Plausible Wertebereiche – *Preise/Mengen/Beträge in pos_receipt_line, pos_receipt_header, delivery_line; Wetterwerte in weather_hourly*

## Befunde und Umgang damit

| Befund | Datenbasis (Tabelle: Spalten) | Umfang | Auswirkung | Umgang |
|---|---|---|---|---|
| **Stornos als Gegenbons:** Stornierte Bons bestehen vollständig aus negativen Positionen und sind eindeutig gekennzeichnet | pos_receipt_header: gross_receipt_value, receipt_status, cancellation_flag · pos_receipt_line: quantity, fuel_volume_liter, line_value_gross | 4.890 Bons, 11.696 Positionen | Summen ergeben automatisch den Nettowert; beim Zählen von Bons würden Stornos mitgezählt | Kennzeichen `ist_storno`; Umsätze/Liter inkl. Stornos summieren, Bonanzahl/Anbindung ohne Storno-Bons (V6a, W10, K4, H6, H7) |
| **Nicht zugeordnete Produkte an der Kasse** | pos_receipt_line: product_id, product_recognized_flag | 64.217 Positionen, 0,7 % Umsatz | keine Warengruppe, kein Einkaufspreis | Kennzeichen `produkt_zugeordnet`; im Gesamtumsatz enthalten, in Gruppen-/Margenanalysen ausgeschlossen (V4) |
| **Nicht zugeordnete Produkte in Lieferungen** | delivery_line: product_id, product_assignable_flag | 11.763 Positionen (8,5 %) | Einkaufspreis keinem Produkt zuordenbar | für Logistik nutzbar, für Einkaufspreise je Produkt ausgeschlossen (V7) |
| **Nicht gekennzeichneter Preisnachlass** (10 % bzw. 5 %, zufällig verteilt, unabhängig von App) | pos_receipt_line: quantity, unit_price_gross, line_value_gross, discount_amount, promotion_id, raw_product_description, transaction_timestamp, station_id · pos_receipt_header: app_customer_id | 78.992 Positionen (~4 % Shop) | Umsatz über Menge × Preis zu hoch | Umsatz = line_value_gross (bestätigt: Bonwert = Summe der Positionswerte); Zusatzfeld `nachlass_implizit` (K5c–K5e, H3) |
| **Rundungsdifferenzen** (max. ±6 Cent) | pos_receipt_line: quantity, unit_price_gross, line_value_gross · delivery_line: quantity_delivered, purchase_price_net, net_line_value | 305.600 Bon-, 14.010 Lieferpositionen | vernachlässigbar | gespeicherte Beträge verwenden (K5b, K9a) |
| **Keine Rabatte erfasst** | pos_receipt_line: discount_amount · delivery_line: discount_net | alle Positionen | Aktionswirkung nicht über Rabatte messbar | Aktionswirkung über Absatz/Umsatz bewerten (K5a, K9b) |
| **Einheitlich 19 % MwSt** | pos_receipt_line: vat_rate | alle Positionen | Vereinfachung | Netto = Brutto / 1,19 |
| **Fracht separat vom Warenwert** | delivery_line: net_line_value, freight_cost | alle Lieferpositionen | Einstandskosten ohne Fracht zu niedrig | Einstandskosten = Warenwert + Fracht (K9a) |
| **Lieferungen im Dezember** | delivery_header: order_date, delivery_date, _quelle | 70 Lieferungen | Randeffekt | Zuordnung nach Bestellmonat (W3a) |
| **Regenkennzeichen uneinheitlich** | weather_hourly: precipitation_mm, rain_flag, snow_flag, weather_condition | 260 Stunden (0,15 %) | gering | Niederschlagsmenge statt Kennzeichen (K16a) |
| **Koordinaten unplausibel** | station_master: latitude_synthetic, longitude_synthetic, state | alle 60 Stationen | keine Geo-Analysen | nicht verwenden; Region über station_id-Präfix (Z5) |
| **Gleichverteilte Bonzahlen** (Ø 164/Tag, 120–216; 300.000 Bons/Monat) | pos_receipt_header: station_id, business_date | alle Stationen | Kundenfrequenz nicht vergleichbar; vermutlich Stichprobe | Vergleiche nur pro Bon (Z1a) |
| **Kontrollquelle nicht abstimmbar** (Ø-Preis in allen Gruppen ~4,2–4,5 €, Verhältnis zur Kasse schwankt stark) | control_source_weekly: station_id, control_period_start, product_group, reported_quantity, reported_gross_revenue · pos_receipt_line: line_value_gross, quantity · product_master: product_group | gesamte Quelle | Vollständigkeit nicht belegbar; gemeldete Marge nicht nutzbar | nicht für Abstimmung/Margen verwenden (C1, C2) |
| **Wäschen passen nicht zur Ausstattung:** Alle 8 Stationen ohne Waschanlage verkaufen Wäschen (je ~540–600), 2 Stationen mit Anlage (BE001, BE002) verkaufen keine; Menge je Station sonst nahezu gleich | station_master: carwash_available, carwash_type · pos_receipt_line: product_id, station_id · product_master: product_category | 8 bzw. 2 von 60 Stationen | Stationsvergleiche bei Wäschen und „Ausbau Waschanlage“ nicht aussagekräftig | Marge je Wäsche (Preis − Standardkosten) auswertbar; keine Stationsvergleiche/Ausbauempfehlung (K17, K18) |
| **Einkaufseinheit ohne Bedeutung:** Alle 426 Produkte wurden sowohl als „case“ als auch als „piece“ geliefert, mit identischem Preis und gleich großen Mengen | delivery_line: purchase_unit, purchase_price_net, quantity_delivered, product_id | 25.090 Positionen „case“ | Bei echten Kartons wäre der Einkaufspreis je Stück um den Faktor Kartongröße falsch | purchase_unit ignorieren; Preis und Menge gelten je Stück (Annahme A8; geprüft in 08_modell_features) |
| **Shopartikel ohne Einkaufspreis:** Produkte, die verkauft, aber in keiner zugeordneten Lieferung enthalten sind | pos_receipt_line: product_id · delivery_line: product_id, quantity_delivered | 22.938 Positionen, 106.534 € netto (~1,5 % Shopumsatz) | kein Einstand → kein Rohertrag für diese Positionen | Einstand bleibt leer, Kennzeichen `einstand_vorhanden = False`; im Umsatz enthalten, in Margenanalysen ausgeschlossen (08_modell_features) |
| **Untergrenze bei Tankungen:** 1,9 % der Tankungen liegen exakt auf 5,0 l, kaum Werte knapp darüber – kleinere Mengen offenbar auf 5 l angehoben | pos_receipt_line: fuel_volume_liter · Arbeitstabelle bon: liter | 15.482 von 812.581 Tankungen | Ø Liter je Tankung minimal überschätzt; Kleinsttankungen nicht realistisch abgebildet | als Grenze dokumentieren; keine Aussagen über Tankungen < 5 l (09_eda) |
| **Öffnungsmodell ohne Wirkung:** Stationen mit Öffnungsmodell „extended“ verkaufen nachts (22–6 Uhr) im gleichen Umfang wie 24x7-Stationen (je 11,0 % der Bons) | station_master: opening_model · Arbeitstabelle bon: station_id, stunde | 46.086 Nacht-Bons an den „extended“-Stationen (ca. 21 Stationen) | Öffnungsmodell nicht als Merkmal für Öffnungszeiten nutzbar | Öffnungszeiten nur über tatsächliche Verkäufe je Stunde bewerten, nicht über opening_model (09_eda) |
| **AdBlue mit Tankmengen wie Kraftstoff:** Alle Sorten haben dieselbe Ø-Menge je Tankung (Anteil Liter = Anteil Tankungen), auch AdBlue (~34 l) – real werden meist wenige Liter bzw. Kanister gekauft | pos_receipt_line: fuel_volume_liter, raw_product_description | 1,39 Mio. l AdBlue | AdBlue-Mengen und -Rohertrag vermutlich überschätzt | AdBlue in Mix-Szenarien nicht verwenden; als Vereinfachung dokumentieren (10_analyse_kraftstoff) |
| **Einkaufspreise ändern sich im Zeitraum (Methodik):** Getränke ab Bestellmonat Oktober im Einkauf ~+10 %; der Shop-Einstand war in `08` als Durchschnitt über 4 Monate gerechnet → August-Marge zu niedrig, Sep–Nov zu hoch, Margenentwicklung umgekehrt dargestellt | delivery_line: purchase_price_net, net_line_value, freight_cost, product_id · Arbeitstabelle bonposition: einstand | 163 Getränke, alle Shop-Rohertragswerte | Shop-Rohertrag und -marge zeitlich verzerrt | Einstand je Produkt und Monat berechnen (Korrektur in `08_modell_features`), abhängige Zahlen neu rechnen (11_analyse_shop) |
| **Auffälliger Sprung um 23 Uhr:** Bons je Stunde folgen einer Glockenkurve um 13 Uhr; um 23 Uhr doppelt so viele Bons wie um 22 Uhr (3,7 % vs. 1,9 %), 0 Uhr leicht über 1 Uhr – Ursache nicht direkt belegt; starkes rechnerisches Indiz: Tageszeiten folgen einer Glockenkurve (Mitte 14,00 Uhr, Breite 5,00 h), Überschuss um 23 Uhr (2,32 %-Pkt.) und 0 Uhr (0,25) entspricht genau der rechnerischen Masse nach 24 bzw. vor 0 Uhr (2,28 bzw. 0,26); Kassenschluss, Buchungsvorgang und andere Kundschaft per Gegenprobe ausgeschlossen (EK-33) | pos_receipt_header: transaction_timestamp · Arbeitstabelle bon: stunde | ca. 2 % der Bons zu viel um 23 Uhr | Nachtertrag (22–6 Uhr) evtl. überschätzt | Für Nacht-Szenarien beide Varianten rechnen (23 Uhr wie gemessen / wie 22 Uhr), Daten nicht ändern (09_eda) |

## Offene Punkte
- ~~Einstandspreis Kraftstoff netto oder brutto?~~ **Entschieden (A4):** brutto. Netto ergäbe −9,0 ct/l Marge (unplausibel),
  brutto +15,3 ct/l – im Rahmen der Branchenangabe von 12–20 ct/l für Transport, Lager, Vertrieb und Marge (en2x, 30.03.2026).
  Netto-Variante bleibt als Sensitivität erhalten (`einstand_sensitivitaet`).
  *Datenbasis: pos_receipt_line: unit_price_gross, vat_rate, fuel_volume_liter · fuel_daily_cost_reference: transfer_price_per_liter, freight_component_per_liter*
- **Stichprobe?** Ob die Kassendaten vollständig sind, lässt sich mangels abstimmbarer Referenz nicht prüfen.
  *Datenbasis: pos_receipt_header: receipt_id, station_id, business_date · control_source_weekly (siehe Befund Kontrollquelle)*

## Dokumentation der Lieferung
- Lieferanten-, Distributoren- und Aktionsstamm fehlen im Datenkatalog.
- Datenkatalog ohne Spaltenbeschreibungen (keine Typen, Einheiten, Schlüssel).
- Datenkatalog weicht in Name und Größe vom Manifest ab (`Datenkatalog_und_Bewertung.xlsx`, 6.179 Byte, geliefert: `Datenkatalog.xlsx`, 11.942 Byte).

## Zusatzfelder in den Arbeitstabellen (`data/features`)
`ist_storno` · `ist_kraftstoff` (Liter ≠ 0) · `produkt_zugeordnet` · `nachlass_implizit` · `umsatz_netto` · `region_code` (aus Stations-ID) ·
`einstand` / `einstand_sensitivitaet` / `einstand_vorhanden` · `rohertrag` · `einstand_inkl_fracht` · `regen` (aus Niederschlagsmenge)
