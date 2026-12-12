# Datenmodell (Sternschema)

```mermaid
%%{init: {'theme': 'default', 'themeVariables': {'background': '#ffffff'}}}%%
erDiagram
    dim_station ||--o{ fact_bonposition : "station_id"
    dim_datum ||--o{ fact_bonposition : "datum"
    dim_stunde ||--o{ fact_bonposition : "stunde"
    dim_produkt ||--o{ fact_bonposition : "product_id"
    dim_aktion |o--o{ fact_bonposition : "promotion_id"
    dim_bon ||--o{ fact_bonposition : "receipt_id"
    dim_app_kunde |o--o{ dim_bon : "app_customer_id"
    dim_station ||--o{ fact_lieferposition : "station_id"
    dim_datum ||--o{ fact_lieferposition : "datum"
    dim_produkt ||--o{ fact_lieferposition : "product_id"
    dim_lieferung ||--o{ fact_lieferposition : "delivery_id"
    dim_lieferant ||--o{ dim_lieferung : "supplier_id"
    dim_distributor ||--o{ dim_lieferung : "distributor_id"
    dim_station ||--o{ fact_wetter : "station_id"
    dim_datum ||--o{ fact_wetter : "datum"
    dim_stunde ||--o{ fact_wetter : "stunde"
    fact_bonposition {
        string receipt_id FK
        int line_number
        string station_id FK
        date datum FK
        int stunde FK
        datetime zeitstempel
        string product_id FK
        string promotion_id FK
        float menge
        float liter
        float umsatz_brutto
        float umsatz_netto
        float nachlass_implizit
        float einstand
        float rohertrag
        bool ist_kraftstoff
        bool produkt_zugeordnet
    }
    fact_lieferposition {
        string delivery_id FK
        int delivery_line_number
        string station_id FK
        date datum FK
        string product_id FK
        float menge_bestellt
        float menge_geliefert
        float warenwert_netto
        float fracht
        float einstand_inkl_fracht
        bool produkt_zugeordnet
    }
    fact_wetter {
        string station_id FK
        date datum FK
        int stunde FK
        float temperatur_c
        float niederschlag_mm
        float sonnenminuten
        float bewoelkung_prozent
        string wetterlage
    }
    dim_bon {
        string receipt_id PK
        string app_customer_id FK
        string zahlungsart
        string terminal
        bool ist_storno
        bool hat_kraftstoff
        bool hat_shop
        int anzahl_positionen
    }
    dim_lieferung {
        string delivery_id PK
        string supplier_id FK
        string distributor_id FK
        date bestelldatum
        date lieferdatum
        date rechnungsdatum
        string status
        int lieferzeit_tage
    }
    dim_station {
        string station_id PK
        string region_code
        string state
        string station_type
        int shop_size_sqm
        int number_of_fuel_pumps
        bool carwash_available
        string carwash_type
        bool gastro_available
        string opening_model
    }
    dim_produkt {
        string product_id PK
        string product_name
        string product_group
        string product_category
        string product_subcategory
        string brand_type
        float uvp
    }
    dim_aktion {
        string promotion_id PK
        string promotion_name
        string promotion_type
        date valid_from
        date valid_to
    }
    dim_app_kunde {
        string app_customer_id PK
        date registration_date
        string home_region
        string value_segment
    }
    dim_lieferant {
        string supplier_id PK
        string supplier_type
        bool unknown_supplier_flag
    }
    dim_distributor {
        string distributor_id PK
        string distributor_name
    }
    dim_datum {
        date datum PK
        string monat
        int kw
        string wochentag
        bool wochenende
    }
    dim_stunde {
        int stunde PK
        string tageszeit
    }
```
