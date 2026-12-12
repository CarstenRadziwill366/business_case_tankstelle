# Quellen der Präsentationen – Spickzettel

Für jede Zahl auf den Folien steht hier, woher sie stammt: Notebook und Schritt, Nummer in der Doku (EK = `docs/erkenntnisse.md`, P = `docs/potenziale.md`, A/G/D = `docs/annahmen_und_grenzen.md`) und, wo vorhanden, die Seite im Power-BI-Report (`powerbi/Tankstelle.pbip`).

Grundregeln für Rückfragen:
- **Zeitraum:** 01.08.–30.11.2026 = 122 Tage. Hochrechnung aufs Jahr immer **× 365 / 122** (Ausnahme Getränke: Monatswert × 12).
- **Rohertrag** = Nettoumsatz − Einstand (Einkaufspreis inkl. Fracht). Positionen ohne Einkaufspreis (87.155) haben keinen Rohertrag und sind in Margen ausgenommen (A7, 08).
- **Szenario-Spannen:** niedrig / mittel / hoch = frei gewählte Quoten oder Kosten, alles andere aus den Daten.

---

## Präsentation 1 – Vorstellung des Business Case

### Folie 1 · Titel
| Zahl | Quelle |
|---|---|
| 60 Stationen | `station_master`, Notebook 01/05; EK-05 |
| August bis November 2026 | Datenzeitraum, Notebook 01 (Manifest), 08 |
| Auftrag | Case-E-Mail |

### Folie 2 · Vorgehen
| Zahl | Quelle |
|---|---|
| 7 Schritte, 16 Notebooks | Ordner `notebooks/` 01–16 |
| 115 Prüfungen | Notebook 06, `reports/befunde.csv`; Power BI: Seite „Datenqualität“ |

### Folie 3 · Annahmen und Grenzen
| Punkt | Quelle |
|---|---|
| Negative Mengen = Stornos | A3 (Befund V6/V6a, Notebook 06) |
| Einkaufspreis Kraftstoff brutto ÷ 1,19 | A4 (Notebook 08, Variante B; netto ergäbe −9,0 ct/l) |
| Umsatz = bezahlter Zeilenwert | A6 (Befund K5c–K5e) |
| Einstand Shop inkl. Fracht, je Monat | A7, A10 (Notebook 08) |
| Einkaufseinheit ignoriert | A8 (Notebook 08) |
| Szenarioquoten frei gewählt | A9–A15 |
| Grenzen G1, G2/G13, G3, G4, G8, G6 | `annahmen_und_grenzen.md` |
| Datenwünsche D1–D8 | `annahmen_und_grenzen.md` |

### Folie 4 · Datenqualität (Notebook 06)
| Zahl | Quelle |
|---|---|
| 115 Prüfungen | `reports/befunde.csv`, Notebook 06 Speicherzelle |
| ~79.000 Shoppositionen mit versteckten Nachlässen | Befund K5c–K5e (78.992), Notebook 06 |
| 87.155 Positionen ohne Einkaufspreis | Notebook 08 (Einstand Shop), `data/model/fact_bonposition` (einstand leer) |
| Kontrollquelle nicht abstimmbar | Befund C2, Notebook 06; G8 |
| Wäschen passen nicht zur Ausstattung (8 bzw. 2 Stationen) | Befund K17/K18, Notebook 06 Nachtrag; G10 |
| Sprung um 23 Uhr, ~2 % der Bons | Notebook 09 Block 3 (EK-09); Gegenproben Notebook 14 (EK-33) |

### Folie 5 · Datenmodell (Notebooks 07–08)
| Zahl | Quelle |
|---|---|
| 1,2 Mio. Bons | Notebook 08, Bon-Kontrolle (1.200.000) |
| 2,87 Mio. Positionen | Notebook 16, `fact_bonposition` (2.872.711) |
| 60 Stationen, 122 Tage | `dim_station`, `dim_datum` (Notebook 16) |
| 7.491 Lieferungen | `dim_lieferung` (Notebook 16) |
| 150.000 App-Kunden | `app_customer_master`; EK-24 |
| Tabellen, PK/FK | `src/modell.py` (MODELL, BEZIEHUNGEN); Diagramm `docs/datenmodell.md`, `.drawio` |

### Folie 6 · Ausgangslage (Notebook 09)
| Zahl | Quelle |
|---|---|
| 6,42 Mio. € Rohertrag | EK-01 (Summe der drei Bereiche); Power BI: „EDA Überblick“ |
| Kraftstoff 66 %, 4,21 Mio. €, Marge 10,7 % | EK-01, Notebook 08 |
| Shop 30 %, 1,93 Mio. €, Marge 27,5 % | EK-01, EK-20 |
| Wäsche 4 %, 0,28 Mio. €, Marge 65,6 % | EK-01 |
| Titel „Tageszeit macht den Unterschied, die Stationen nicht“ | Zusammenfassung aus EK-05, EK-09, EK-11 |
| Zwei Kundengruppen: 8 € vs. 66 €, 32 % reine Shopbons (382.529 vs. 812.581 Tankbons), Schnitt 47 € | Notebook 09, EK-02 |
| Tagesverlauf: Glocke, Spitze 13–14 Uhr; nachts 200–700 €/h, mittags > 4.000 €/h Rohertrag netzweit | Notebook 09 (Uhrzeit), EK-09; Glockenkurve Mitte 14,00 Uhr: Notebook 14, EK-33 |
| Stationen < 1 % Streuung: Bonwert 64,70–66,05 €, Shopmarge 27,2–27,6 %, Anbindung 74,6–77,0 % | Notebook 09 Block 2, EK-05 (Variationskoeffizient 0,27–0,86 %) |
| Fläche, Zapfsäulen, Gastro erklären nichts (Korrelation betragsmäßig < 0,25) | Notebook 09, EK-11 |
| ~300 Tsd. Bons je Monat, kein Wochentagseffekt | Notebook 09, EK-09, EK-10 |
| Mixwechsel ab September: Getränke → Gastro | Notebook 09/11, EK-18 |

### Folie 7 · Kraftstoff (Notebook 10)
| Zahl | Quelle |
|---|---|
| Verkaufspreis konstant, Einkauf ±5 % täglich | Notebook 10 Schritt 2, EK-15 |
| 0 % Weitergabe der Einkaufsschwankung | Notebook 10 Schritt 2, EK-15 (Weitergabequote 0 bei 0/1/2 Tagen Verzögerung) |
| Tagesmarge E10 9–22 ct je Liter | Notebook 10 Schritt 2, EK-15 |
| Premiumanteil 11 % Benzin, 19 % Diesel | Notebook 10 Schritt 3, EK-16 |
| Kein Preissprung um 12 Uhr | Notebook 10 Schritt 1, EK-14 |
| Marge in % je Sorte 9,8–11,0 % | Notebook 10 Schritt 3, EK-16 |
| Regionen ohne signifikanten Unterschied | Notebook 10 Schritt 2 (ANOVA, p 0,08–0,90), EK-06/EK-15 |
| +0,5 / 1 / 2 ct → 348 / 697 / 1.393 T€ | Notebook 10 Schritt 4, P10, A9 |
| Lohnt bis 2,7 / 5,2 / 9,9 % Mengenverlust | Notebook 10 Schritt 4 (Verlustschwelle Δ/(m+Δ)), P10 |
| Premium je Liter +1,3 bis +1,7 ct | EK-16 |
| App-Coupon 8–30 T€, Obergrenze 72 T€ | Notebook 10 Schritt 4, P9 (7.500 / 18.800 / 30.100 €) |
| App-Kunden tanken 8 % der Kraftstoffmenge | Notebook 10 Schritt 4 (App-Anteil je Sorte 8,0–8,1 %), P9 |
| Premium-Mehrmarge je Liter: Diesel→PremiumDiesel 1,3 ct, E5→Premium95 1,6 ct, E10→Premium95 1,7 ct | Notebook 10 Schritt 3, EK-16 |
| Einstand = Einkaufspreis je Liter | `fuel_daily_cost_reference` (je Tag, Sorte, Region), A4 |

### Folie 8 · Getränke (Notebook 11, Schritt 1)
| Zahl | Quelle |
|---|---|
| Einkauf +10 % ab Oktober | Notebook 11 Schritt 1, Index-Heatmap; EK-17; Power BI: „Shop“ |
| Marge Aug 29,8 / Sep 29,6 / Okt 22,6 / Nov 22,3 % | Notebook 11 Schritt 1, Zelle „Arbeitstabelle neu laden“; EK-17 |
| ~405.000 €/Jahr, 33.800 €/Monat | dieselbe Zelle (67.533 € Okt–Nov ÷ 2 × 12); P11 |
| +7,1 % Getränkepreis | dieselbe Zelle; P11 |
| Einstand je Produkt und Monat | Notebook 08, A10 |

### Folie 9 · Shop (Notebook 11)
| Zahl | Quelle |
|---|---|
| ~74.000 Positionen mit Nachlass | Notebook 11 Schritt 2 (73.993); EK-19 |
| 25.300 € in vier Monaten | Notebook 11 Schritt 2 (25.303 €) |
| 19–76 T€ pro Jahr | 75.700 € × 25 / 50 / 100 % ungewollt; P7, A15 |
| Marge je Warengruppe 24–29 % | Notebook 11 Schritt 3, EK-20 |
| Absatz folgt Monat, nicht Temperatur | Notebook 11 Schritt 4a/4b, EK-21 |
| Getränke −21 %, Gastro +90 % | Notebook 11 Schritt 1 (Mix je 1.000 Bons), EK-18 |
| Shopquote 75,6 % | Notebook 11 Schritt 5a, EK-22 |
| Warenkorb ~7,50 € | Notebook 11 Schritt 6, EK-23 |
| 79.251 inaktive App-Kunden, 87–347 T€ | Notebook 11 Schritt 7a–7c, EK-24, P12, A11 |
| 1,3 % des Shop-Rohertrags als Nachlass | Notebook 11 Schritt 2 (25.303 € ÷ Shop-Rohertrag), EK-19 |
| 92 % davon 10-%-Nachlässe; je Gruppe 1,2–1,5 % | Notebook 11 Schritt 2 (Tabelle je Satz, Grafik je Warengruppe), EK-19 |
| 3 Saisonprofile: kalt −45 % bis Nov (Index 55), warm ×2,6 (Index 263) | Notebook 12 Schritt 2b (Index je Kategorie), EK-26 |
| Temperatur −4,9 % je °C, mit Monat 0 % (Gastro) | Notebook 11 Schritt 4b, EK-21 |
| 53 % der App-Kunden ohne Kauf | Notebook 11 Schritt 7a/7b (52,8 %), EK-24 |
| Warenkorb App 7,53 € vs. ohne 7,51 € | Notebook 11 Schritt 6, EK-23 |
| Segment „high“ kauft nicht mehr (je ~47 % aktiv) | Notebook 11 Schritt 7a, EK-24 |

### Folie 10 · Aktionen (Notebook 12)
| Zahl | Quelle |
|---|---|
| PROMO01: Index 109 / 109 | Notebook 12 Schritt 2b, EK-26 |
| PROMO01: erster Vergleich +31 Prozentpunkte (falsche Kontrollgruppe) | Notebook 12, EK-26 |
| PROMO03: 0 gekennzeichnete Bons | Notebook 12, EK-28/EK-29 |
| +31 Prozentpunkte (Fehlversuch) | Notebook 12 Schritt 2, EK-26 |
| PROMO02: Premium-Anteil 32,7 % vs. 33,4 % | Notebook 12 Schritt 3, EK-28 |
| PROMO03: keine Bons, Energy −0,2 % | Notebook 12 Schritt 1 und 4, EK-25, EK-29 |
| Empfehlung Testdesign | P13 |

### Folie 11 · Beschaffung (Notebook 13)
| Zahl | Quelle |
|---|---|
| Lieferquote 96,9 % (96,94) | Notebook 13 Schritt 1, EK-30 |
| Partner 96,8–97,2 % | Notebook 13 Schritt 1 (96,75–97,17) |
| Fracht 1 %, Lieferzeit 1–3 Tage | Notebook 13 Schritt 1; Detailprüfung in EK-30 |
| 18–73 T€ entgangener Rohertrag | Notebook 13 Schritt 2, P8, A12 |
| Tabak 13 % Stück / 31 % Wert | Notebook 13 Schritt 2b, EK-31 |
| 52 % der Produkte = 80 % Rohertrag | Notebook 13 Schritt 3, EK-32 |

### Folie 12 · Öffnungszeiten (Notebook 14)
| Zahl | Quelle |
|---|---|
| 3–17 € je Station und Stunde (0–5 Uhr) | Notebook 14 Schritt 1, EK-33; Power BI: „Öffnungszeiten“ |
| Spitze 13 Uhr 70 €/h; 49 € je Station und Nacht, davon Shop 15 € | Notebook 14 Schritt 1–2, EK-33, P14 |
| 23 Uhr: Überschuss ≈ Lücke der Nachtstunden (Indiz, kein Beweis) | Notebook 14 Schritt 1, EK-33 (Glockenkurve Mitte 14 Uhr, Breite 5 h) |
| 70 € um 13 Uhr | Notebook 14 Schritt 1 |
| Kosten 25 / 35 / 45 €/h | frei gewählt, A13 |
| 1,4–5,6 Mio. € | Notebook 14 Schritt 2 (Heatmap), EK-34, P14 |
| 23 Uhr auffällig, Ursache offen | Notebook 14 Gegenproben, EK-33 |

### Folie 13 · Wäsche und Fläche (Notebook 14)
| Zahl | Quelle |
|---|---|
| Basic 5,35 € / Premium 10,10 € | Notebook 14 Schritt 3, EK-35 |
| Programme je ⅓ | EK-28, EK-35 |
| Upsell 17–51 T€ | Notebook 14 Schritt 3, P15 |
| BE001/BE002 ~29 T€ | Notebook 14 Schritt 3, P1 |
| ~97.000 € je Shop, 1.211 € / 441 € je m² | Notebook 14 Schritt 4, EK-36 |
| 3.500 m², 350–700 T€ | Notebook 14 Schritt 4, P16, A14 |
| Ohne Anlage gleich viele Wäschen | EK-35, G10, D8 |

### Folie 14 · Potenziale (Notebook 15)
Alle Werte: `docs/potenziale.md` (P1–P16) und Notebook 15, Zelle 2 (Tabelle `pot`). Sicherheit und Stufe: Einstufung in Notebook 15.

### Folie 15 · Priorisierung und nächste Schritte
| Zahl | Rechnung / Quelle |
|---|---|
| Stufe 1 ~440 T€ | P11 405 T€ + P7 mittel 38 T€; EK-37 |
| Stufe 2 1,9–7,3 Mio. € | P14 1,44–5,59 + P10 0,35–1,39 + P12 0,09–0,35 Mio. € |
| Stufe 3 ~120 T€ | P8 37 + P15 34 + P1 29 + P9 19 T€ (mittel) |
| Stufe 4 ~525 T€ | P16 mittel |

---

## Präsentation 2 – Management Summary

### Folie 1 · Empfehlung
| Stufe | Aussage auf der Folie | Quelle |
|---|---|---|
| 1 Sofort | Getränkepreise +7,1 % oder Einkauf nachverhandeln | NB 11 Schritt 1, P11 |
| 1 Sofort | Einkauf Getränke seit Oktober +10 %, Verkaufspreise gleich | NB 11 Schritt 1 (Index-Heatmap), EK-17 |
| 1 Sofort | Kassennachlässe ohne Kennzeichen | NB 06 K5c–K5e, NB 11 Schritt 2, EK-19 |
| 1 Sofort | Wert ~440 T€ = 405 T€ (P11) + 38 T€ (P7 mittel) | NB 15, P7, P11, A15 |
| 2 Pilot | Nachts nur 3–17 € Rohertrag je Station und Stunde | NB 14 Schritt 1, EK-33 |
| 2 Pilot | Kraftstoffpreise folgen nicht dem Einkauf | NB 10 Schritt 2, EK-15 |
| 2 Pilot | 53 % der App-Kunden kaufen nicht | NB 11 Schritt 7a/7b, EK-24 |
| 2 Pilot | Wert 1,9–7,3 Mio. € = P14 (1,44–5,59) + P10 (0,35–1,39) + P12 (0,09–0,35) | NB 15, P10, P12, P14 |
| 3 Mitnehmen | Tabak: 31 % des Werts der Fehlmengen | NB 13 Schritt 2b, EK-31 |
| 3 Mitnehmen | Premium-Wäsche bringt doppelten Rohertrag (10,10 € vs. 5,35 €) | NB 14 Schritt 3, EK-35 |
| 3 Mitnehmen | Wert ~120 T€ = P8 37 + P15 34 + P1 29 + P9 19 T€ | NB 15 |
| 4 Langfristig | Jeder Shop ~97.000 €/Jahr, egal ob 80 oder 220 m² | NB 14 Schritt 4, EK-36 |
| 4 Langfristig | Wert ~525 T€ (P16 mittel, 150 €/m²) | NB 14 Schritt 4, P16, A14 |
| Definition | Versteckte Nachlässe: ~74.000 Positionen (73.993) | NB 11 Schritt 2 |
| Definition | Kontrollstationen: Vergleich Test- vs. Vergleichsstationen | Methode aus NB 12 (Kontrollgruppe), P13 |

### Folie 2 · Herleitung der Werte
| Zeile | Rechnung | Quelle |
|---|---|---|
| Getränke | Einkauf 1,547 € → 1,822 €; Marge 29,8 → 22,3 %; 33.766 €/Monat × 12 = 405.198 € | Notebook 11 Schritt 1, P11 |
| Nachlässe | 25.303 € × 365/122 = 75.700 €; × 25–100 % | Notebook 11 Schritt 2, P7, A15 |
| Nacht | 0–5 Uhr Summe 48,5 € (Shop 14,6 €) je Station und Nacht; Kosten 6 h × 25–45 €; × 60 × 365 | Notebook 14 Schritt 1 (Tabelle) und 2, A13 |
| Kraftstoff | 27,7 Mio. l × 365/122 = 82,9 Mio. l; 1 ct brutto = 0,84 ct netto | Notebook 10 Schritt 4, P10 |
| App | 79.251 × 10 % × 4,04 Bons/Jahr × 5,41 € = 173.300 € | Notebook 11 Schritt 7c, P12, A11 |

### Folie 3 · Vorgehen
Wie Präsentation 1, Folien 2–6 und `docs/analyseplan.md`.
