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
| W1 Shop-Anbindung | ja, als Szenario | 75 % der Tankungen mit Shopkauf; Stationen gleich (EK-05) | Tankkunden ohne Shopkauf; Szenario „+x Prozentpunkte Anbindung“ |
| F2 Beschaffung | ja | Lieferquote 96,9 % (P8) | Lieferquote je Lieferant/Distributor, Fehlmengen bei verkaufsstarken Produkten |
| W2 App | prüfen | 8 % der Bons mit App, 150.000 Registrierte | Aktivierungsquote, Warenkorb mit/ohne App |
| W3 Aktionen | eingeschränkt | keine Rabatte erfasst; September-Aktion überlagert vom Niveausprung (EK-10) | Absatz der Aktionsprodukte im/außerhalb des Zeitraums |
| F1 Öffnungszeiten | nur Szenario | Öffnungsmodell ohne Wirkung (EK-07); 23-Uhr-Artefakt (EK-09); keine Kosten (G1) | bereinigter Nachtertrag vs. angenommene Kosten |
| E3 Wäsche | stark eingeschränkt | unabhängig von Ausstattung und Wetter (G10, EK-12) | Marge je Wäsche, P1 als Hinweis |
| Standortmodell | in alter Form nicht | Stationsmerkmale erklären nichts (EK-05, EK-11) | ersetzt durch die zwei Modelle unten |

## Analytische Modelle („belastbares Modell“ laut Aufgabe)
1. ~~Kostenweitergabe-Modell Kraftstoff (E1)~~ **entfällt:** Verkaufspreise konstant, Einstand zufällig, Weitergabequote 0 (EK-15). Kraftstoff stattdessen über Sortenmix (Marge je Sorte) und Preisszenarien bewerten.
2. **Temperatur-Nachfrage-Modell Shop (E2, P6):** Absatz temperaturabhängiger Kategorien in Abhängigkeit von der Temperatur, bereinigt um die Saison → Prognose für Bestands-/Frischeplanung.

## Reihenfolge der Notebooks
`10_analyse_kraftstoff` → `11_analyse_shop` (inkl. Anbindung, Nachlässe, Temperatur) → `12_analyse_beschaffung` →
`13_analyse_app_aktionen_oeffnung_waesche` → `14_priorisierung` → `15_export_powerbi`

Danach: Management Summary (`docs/management_summary.md`) und Präsentation – Grundlage: `erkenntnisse.md`, `potenziale.md`, Priorisierung.
