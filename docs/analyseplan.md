# Analyseplan (angepasst nach der EDA)

**Kernaussage der EDA:** Die Daten sind über Stationen, Uhrzeiten, Wochentage und Kategorien extrem gleichmäßig
(EK-04, EK-05, EK-08, EK-13). Vergleiche zwischen Stationen tragen daher nicht. Potenziale liegen in Mustern über
**Zeit, Produkt, Preis, Kostenweitergabe und Temperatur** sowie in **Szenarien**.

Echte Muster: Marge je Liter nach Region (EK-06), Tagesverlauf der Bonanzahl (EK-09), Niveausprung Shop ab September (EK-10),
Temperatureinfluss auf den Shop-Mix (EK-12).

## Schema je Potenzial
1. Frage in einem Satz → 2. Kennzahl → 3. Vergleich/Muster → 4. Potenzial in € (4 Monate, hochgerechnet aufs Jahr) →
5. Annahmen und Grenzen → 6. Ergebnis als Erkenntnis (EK) und Eintrag in `potenziale.md`

## Bewertung der Themen

| Thema | trägt? | Begründung | Fokus |
|---|---|---|---|
| E1 Kraftstoffmarge | ja – Hauptthema | 66 % des Rohertrags (EK-01); Marge je Region systematisch verschieden (EK-06) | Weitergabe der Einstandspreise in Verkaufspreise je Region/Sorte/Zeit; Marge je Sorte; Prüfung auf Preismuster der 12-Uhr-Regel |
| E2 Shopmarge | ja | Niveausprung ab September (EK-10, P5); Temperatur steuert Mix (EK-12, P6) | Ursache Niveausprung, Marge je Kategorie, versteckte Nachlässe (P7) |
| W1 Shop-Anbindung | ja, als Szenario | 75 % der Tankungen mit Shopkauf; Stationen gleich (EK-05) | Tankkunden ohne Shopkauf; Szenario „+x Prozentpunkte Anbindung“ – **Ergebnis:** Shopquote bei allen Merkmalen gleich (EK-22), kein Modell möglich |
| F2 Beschaffung | ja | Lieferquote 96,9 % (P8) | Lieferquote je Lieferant/Distributor, Fehlmengen bei verkaufsstarken Produkten |
| W2 App | prüfen | 8 % der Bons mit App, 150.000 Registrierte | Aktivierungsquote, Warenkorb mit/ohne App |
| W3 Aktionen | eingeschränkt | keine Rabatte erfasst; September-Aktion überlagert vom Niveausprung (EK-10) | Absatz der Aktionsprodukte im/außerhalb des Zeitraums |
| F1 Öffnungszeiten | nur Szenario | Öffnungsmodell ohne Wirkung (EK-07); auffälliger 23-Uhr-Wert (EK-09, Ursache offen); keine Kosten (G1) | bereinigter Nachtertrag vs. angenommene Kosten |
| E3 Wäsche | stark eingeschränkt | unabhängig von Ausstattung und Wetter (G10, EK-12) | Marge je Wäsche, P1 als Hinweis |
| Standortmodell | in alter Form nicht | Stationsmerkmale erklären nichts (EK-05, EK-11) | ersetzt durch die zwei Modelle unten |

## Analytische Modelle („belastbares Modell“ laut Aufgabe)
1. ~~Kostenweitergabe-Modell Kraftstoff (E1)~~ **entfällt:** Verkaufspreise konstant, Einstand zufällig, Weitergabequote 0 (EK-15). Kraftstoff stattdessen über Sortenmix (Marge je Sorte) und Preisszenarien bewerten.
2. **Temperatur-Nachfrage-Modell Shop (E2, P6):** Absatz temperaturabhängiger Kategorien in Abhängigkeit von der Temperatur, bereinigt um die Saison → Prognose für Bestands-/Frischeplanung. **Ergebnis: verworfen** – mit Monat als Kontrolle bleibt kein Temperatureffekt (EK-21); Ersatz für das „belastbare Modell“ offen.

## Reihenfolge der Notebooks
`10_analyse_kraftstoff` → `11_analyse_shop` → `12_analyse_aktionen` → `13_analyse_beschaffung` → `14_analyse_oeffnung_waesche` → `15_priorisierung` → `16_export_powerbi`

**Feste Vorgehensweise (ab 12.12.2026):**

| Notebook | Schritte | Potenzialart | Stand |
|---|---|---|---|
| 11_analyse_shop | 1 Getränkemarge · 2 Nachlässe · 3 Marge je Gruppe · 4 Temperatur · 5 Shopquote · **6 Warenkorb · 7 Wiederkehr App-Kunden** | Ertrag, Wachstum | erledigt (EK-17–EK-24, P7, P11, P12) |
| 12_analyse_aktionen | 3 Aktionen inkl. Wäsche-Aktion: Wirkung mit Kontrollgruppe (Difference-in-Differences), Kosten, Lohnt es sich? | Wachstum | erledigt (EK-25–EK-29, P13) |
| 13_analyse_beschaffung | Lieferquote, Fehlmengen je Lieferant/Distributor (P8) | Effizienz | erledigt (EK-30–EK-32, P8) |
| 14_analyse_oeffnung_waesche | Nachtöffnung (23 Uhr in zwei Varianten), Wäsche, Flächenproduktivität (Rohertrag je m² Shopfläche, EK-11) | Effizienz | erledigt (EK-33–EK-36, P1, P14–P16) |
| 15_priorisierung | alle Potenziale in € und Sicherheit, Reihenfolge | – | erledigt (EK-37, Priorisierung in potenziale.md) |
| 16_export_powerbi | Sternschema nach data/model | – | offen |

**Jeder Schritt:** Markdown (Bezug, Warum) → Code mit Kommentaren → Grafik → Befund-Zeile im Notebook mit → EK-xx → Claude trägt EK/P/G in docs ein und zeigt die Zeilen.
**Notebook abgeschlossen:** alle Schritte mit Befund-Zeile, docs aktuell → git commit + push → erst dann nächstes Notebook.

Danach: Management Summary (`docs/management_summary.md`) und Präsentation – Grundlage: `erkenntnisse.md`, `potenziale.md`, Priorisierung.
