# Annahmen, Grenzen und Datenwünsche

## Annahmen (A)
| Nr | Annahme | Begründung | Auswirkung, falls falsch |
|---|---|---|---|
| A1 | Leere Felder bedeuten „trifft nicht zu“ (z. B. keine App, kein Rabatt, kein Kraftstoff), nicht „Daten fehlen“ | Muster in Stichproben | Fehlquoten würden unterschätzt |
| A2 | Datenkatalog bei uns weicht von Manifest ab (Name/Größe) – Inhalt als gültig angenommen | Datei liegt vor | ggf. fehlende Infos aus „Bewertung“ |
| A3 | Zeilen mit negativer Menge sind Stornos/Rückbuchungen | Befund V6/V6a: negative Liter und Beträge bei Kraftstoff | Umsatz- und Literzahlen wären verzerrt; Prüfung gegen receipt_status/cancellation_flag offen | bestätigt durch K4, H6, H7 (Storno = kompletter Gegenbon) |
| A4 | transfer_price_per_liter wird als **Bruttopreis** (inkl. MwSt) interpretiert | Netto-Interpretation ergibt −9,0 ct/l Marge (unplausibel); Brutto-Interpretation +15,3 ct/l, im Rahmen der Branchenangabe von 12–20 ct/l für Transport, Lager, Vertrieb und Marge (en2x, Preiszerlegung Diesel 30.03.2026) | Kraftstoffmarge wäre um ~24 ct/l zu hoch; Variante A als Sensitivität dokumentiert |
| A5 | Lieferungen werden dem Monat des Bestelldatums zugeordnet | Befund W3/W3a: 70 Lieferungen bestellt 29.11., geliefert 1.–2.12., in Novemberdatei | Monatswerte der Lieferungen leicht verschoben |
| A6 | line_value_gross ist der tatsächlich bezahlte Betrag (maßgeblich für Umsatz), nicht Menge × Stückpreis | Befund K5c–K5e: ~4 % der Shopzeilen mit 5/10 % Nachlass ohne Rabattkennzeichnung | Umsatz/Marge leicht über- oder unterschätzt; Bestätigung über Abgleich Bonkopf vs. Summe Bonzeilen (Prüfblock 5) | bestätigt durch H3/H3b |
| A7 | Fracht (freight_cost) kommt zum Warenwert hinzu: Einstandskosten = net_line_value + freight_cost | Befund K9a: Fracht ist nicht im Zeilenwert enthalten | Shopmarge (E2) zu hoch, falls Fracht unberücksichtigt bleibt |
| A8 | purchase_unit wird ignoriert; Einkaufspreis und -menge gelten je Stück | Alle 426 Produkte in „case“ und „piece“ geliefert, Preis identisch, Mengen gleich groß; Einkaufspreis plausibel unter Netto-Verkaufspreis | Shop-Einstand wäre bei echten Kartons um Faktor Kartongröße falsch |
| A9 | Szenarien Kraftstoff: Menge je Tankung bleibt beim Sortenwechsel gleich; Marge je Liter der Zielsorte unverändert; Preisszenario ohne Mengenreaktion (Obergrenze) plus Verlustschwelle; Hochrechnung 4 Monate → Jahr × 365/122 (Aug–Nov als repräsentativ angenommen). **Herleitung der Stufen:** Reichweite App-Coupon aus den Daten (8 % der Liter). Annahmequoten 10/25/40 % und Wechselanteile 5/10/20 % **ohne externe Quelle frei gewählt** als niedrige/mittlere/hohe Stufe zur Sensitivität – keine Aussage über die tatsächliche Wirkung. Preisstufen +0,5/+1/+2 ct bewusst klein gewählt: an einer Tankstelle schwankt der Preis laut Statista ohnehin um bis zu 10 ct je Tag | keine Preiselastizität und keine Wechselquoten in den Daten (EK-15, EK-16) | Potenziale P9/P10 über- oder unterschätzt; deshalb Spannen und Pilot-Empfehlung |
| A10 | Shop-Einstand je Produkt und Monat = Einkaufspreis der Lieferungen desselben Bestellmonats (inkl. Fracht); ohne Lieferung im Monat Durchschnitt über den Zeitraum (1,2 % der Shoppositionen) | Bestände/Lagerdauer unbekannt (G4) – Ware wird vereinfachend im Monat des Einkaufs verkauft | Bei Lagerdauer > 1 Monat wirken Einkaufspreisänderungen später als dargestellt |
| A11 | Szenario Reaktivierung (P12): Reaktivierte Kunden kaufen danach so oft wie heute aktive (4,04 Bons/Jahr) mit gleichem Rohertrag je Bon (5,41 €); alle Käufe zusätzlich, keine Verlagerung von Nicht-App-Käufen; Quoten 5/10/20 % frei gewählt; Couponkosten nicht abgezogen | Ergebnis ist eine Obergrenze |
| A12 | Szenario Fehlmengen (P8, EK-31): Eine nicht gelieferte Menge wäre sonst zum normalen Rohertrag je Stück verkauft worden. Im 100-%-Fall führt jede Fehlmenge zu einem verlorenen Verkauf; 25/50 % (frei gewählt) berücksichtigen Puffer-Bestand, Ausweichkäufe auf andere Produkte und Nachlieferung. Bestände sind nicht in den Daten | Ergebnis ist eine Spanne mit Obergrenze 73.400 €/Jahr; die Anteile je Warengruppe hängen nicht von der Quote ab |
| A13 | Szenario Nachtschließung (P14): Kosten je besetzter Stunde 25 / 35 / 45 € (Personal inkl. Nachtzuschlag, Energie; frei gewählt); alle 60 Stationen heute nachts besetzt; bei „nur Shop zu“ laufen Tankautomat und Waschanlage ohne Personal weiter, ohne Kundenverlust und ohne Automatenkosten; 23 Uhr wie gemessen bzw. nach Glockenkurve (EK-33); Hochrechnung × 365 Tage | Ergebnis hängt fast vollständig von den Kosten ab; Obergrenze für 60 Stationen |
| A14 | Szenario Fläche (P16): Fläche über der kleinsten Shopgröße (80 m²) bringt keinen Mehrertrag und verursacht 100 / 150 / 200 € Kosten je m² und Jahr (Miete/Pacht, Energie, Reinigung; frei gewählt); Einsparung nur, wenn Fläche abgegeben oder umgenutzt werden kann | Obergrenze, langfristig |
| A15 | Priorisierung P7: 25 / 50 / 100 % der versteckten Nachlässe sind ungewollt (frei gewählt; Rest z. B. Personal- oder Stammkundenrabatt) | Spanne 19–76 T€/Jahr statt nur Obergrenze 76 T€ |

## Grenzen (G)
| Nr | Grenze | Folge für die Analyse |
|---|---|---|
| G1 | Keine Betriebskosten (Personal, Pacht, Energie) | Ertrag nur bis Rohertrag; Effizienz nur über Fläche/Zapfpunkte oder mit Kostenannahmen |
| G2 | Keine Wettbewerbspreise / Umfelddaten | Keine Preiselastizität ggü. Wettbewerb |
| G3 | Nur 4 Monate (Aug–Nov 2026) | Keine Jahressaisonalität, Wachstum nur als Potenzial im Standortvergleich |
| G4 | Keine Bestände / Abschriften | Schwund und Überbestände nur grob über Lieferung vs. Verkauf |
| G5 | Exakt 300.000 Bons je Monat, gleichmäßig auf Stationen verteilt (Ø 164 Bons/Station/Tag, Spanne 120–216) – vermutlich Stichprobe/Generator | Keine Aussagen über Kundenfrequenz je Station; Vergleiche nur pro Bon (Warenkorb, Liter/Tankung, Anbindung, Marge) |
| G6 | Synthetische Daten | Muster ≠ Kausalität; Empfehlungen als Hypothesen für Tests |
| G7 | Stationskoordinaten widersprechen dem Bundesland (zufällig erzeugt) | Keine Karten-/Entfernungsanalysen; Region nur über station_id-Präfix bzw. state |
| G8 | Kontrollquelle (control_source_weekly) nicht mit Kassendaten abstimmbar (Befund C2) | Vollständigkeit der Kassendaten (G5) nicht prüfbar; reported_margin nicht als Referenz für Margen nutzbar (A4 stattdessen über Plausibilität entschieden) |
| G9 | Margen im Shop in allen Warengruppen ähnlich (24–29 %); Waschprogramme gleich häufig verkauft (je ~11.900) – Vereinfachung des Generators | Hebel über Sortiments- bzw. Programm-Mix fallen kleiner aus als in der Realität |
| G10 | Wäschen unabhängig von der Ausstattung verteilt (Stationen ohne Anlage verkaufen Wäschen, BE001/BE002 mit Anlage ohne Verkauf; Befunde K17/K18) | Keine Stationsvergleiche bei Wäschen, keine Ausbauempfehlung für Waschanlagen; Marge je Wäsche auswertbar |
| G11 | Stationen nahezu homogen; Stationstyp, Bundesland, Öffnungsmodell erklären kaum Unterschiede (EK-05) | Benchmarking zwischen Stationen liefert kaum Potenzial; Fokus auf Muster innerhalb der Stationen und Szenarien |
| G12 | Öffnungsmodell („24x7“ / „extended“) zeigt sich nicht in den Verkäufen – auch „extended“-Stationen verkaufen nachts (EK-07) | Öffnungszeiten-Potenzial nur als Szenario (Nachtertrag × Kostenannahme), keine Bestätigung aus den Daten |
| G13 | Kraftstoffpreise konstant, Einstandspreise täglich zufällig ohne Zusammenhang zum Vortag; kein Preismuster innerhalb des Tages (12-Uhr-Regel nicht abgebildet) (EK-14, EK-15) | Keine Preiselastizität und keine Kostenweitergabe schätzbar; Preispotenziale nur als Szenario mit Annahme konstanter Menge |
| G14 | `nachlass_implizit` erfasst nur Abweichungen über 5 ct (Schutz vor Rundung) – 5 %-Nachlässe auf Artikel unter 1 € fallen heraus (EK-19) | Nachlasssumme leicht unterschätzt, vor allem die 5 %-Gruppe; Größenordnung bleibt gleich |
| G15 | Shopabsatz folgt festen Monatsniveaus; innerhalb eines Monats keine Wirkung der Temperatur (EK-21) | Kein Wettermodell möglich; nur 4 Monate → Saison nicht von Einzeleffekten (z. B. Getränkepreis, EK-17) trennbar |
| G16 | App-Bons sind den Kunden zufällig zugeordnet (Poisson, EK-24); Wertsegment ohne Bezug zum Kaufverhalten | Keine Kundenanalyse (Wiederkehr, Kundenwert, Segmentierung) möglich; Reaktivierung nur als Szenario |
| G17 | PROMO03 (Energy-Combo) hat keine gekennzeichneten Verkäufe; Aktionsrabatte sind nicht erfasst (discount_amount leer) (EK-25) | PROMO03 nur indirekt über Absatz bewertbar; Aktionskosten nur über Preisvergleich Aktions- vs. Normalpositionen schätzbar |

## Datenwünsche (D)
| Nr | Benötigte Daten | Wofür |
|---|---|---|
| D1 | Kosten je Station (Personal, Pacht, Energie) | Echter Deckungsbeitrag, Öffnungszeiten-Entscheidung |
| D2 | Wettbewerbspreise je Standort/Tag | Preisstrategie |
| D3 | Personaleinsatzplan | Effizienz je Personalstunde |
| D4 | Bestände, Abschriften | Sortimentsbereinigung, Schwund |
| D5 | Längere Historie | Trends, Saisonalität |
| D6 | Spaltenbeschreibungen (Data Dictionary) | Eindeutige Interpretation (z. B. Rabatt in line_value_gross?) |
| D7 | Abstimmbare Kontrollquelle (z. B. Tagesabschluss Kasse / Buchhaltung) mit dokumentierten Einheiten | Vollständigkeit und Richtigkeit der Kassendaten belegen |
| D8 | Einlösedaten Wäsche (Waschkarte/Gutschein: wo verkauft, wo eingelöst) und bestätigte Ausstattung je Station | Klären, ob Wäschen an Stationen ohne Anlage Gutscheinverkäufe sind oder Zuordnungsfehler (G10, EK-35); erst dann Stationsvergleiche und Ausbau-/Reaktivierungsentscheidungen |