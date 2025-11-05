"""
data_cleaning.py
----------------
Czyści dane z Kaggle (global_health i health_lifestyle),
generuje gotowe CSV do wizualizacji w Dash,
oraz tworzy raport jakości danych (data_quality_report_clean.txt).
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

# 📁 Ścieżki do plików źródłowych
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CLEAN_DIR = os.path.join(DATA_DIR, "clean")
os.makedirs(CLEAN_DIR, exist_ok=True)

# ========================================
# 🩺 CZYSZCZENIE DANYCH O AKTYWNOŚCI
# ========================================

def clean_health_data():
    print("Czyszczenie danych zdrowotnych (health_activity_data.csv)...")

    df = pd.read_csv(os.path.join(DATA_DIR, "health_activity_data.csv"))
    print("Dostępne kolumny:", df.columns.tolist())

    # Ujednolicenie nazw kolumn
    df.columns = df.columns.str.strip().str.replace(" ", "_")

    # Usuwanie duplikatów i braków danych
    df = df.drop_duplicates(subset=["ID"])
    df = df.dropna(subset=["BMI", "Heart_Rate"])

    # Standaryzacja wartości tekstowych
    if "Gender" in df.columns:
        df["Gender"] = df["Gender"].str.strip().str.title()

    # Obliczenie dodatkowych wskaźników (np. wskaźnik aktywności)
    df["Activity_Score"] = (
        df["Daily_Steps"] / df["Daily_Steps"].max() * 0.4
        + df["Exercise_Hours_per_Week"] / df["Exercise_Hours_per_Week"].max() * 0.3
        + (8 - abs(df["Hours_of_Sleep"] - 8)) / 8 * 0.3
    )

    output_path = os.path.join(CLEAN_DIR, "health_activity_clean.csv")
    df.to_csv(output_path, index=False)
    print(f"Zapisano: {output_path}")
    print(f"   Wierszy: {len(df)}, Kolumn: {len(df.columns)}\n")
    return df

# ========================================
# 🌍 CZYSZCZENIE DANYCH KRAJOWYCH (Global Health Statistics.csv)
# ========================================

def clean_country_data():
    print("🌍 Czyszczenie danych krajowych (Global Health Statistics.csv)...")

    # Wczytaj dane z poprawnej ścieżki
    df2 = pd.read_csv(os.path.join(DATA_DIR, "Global Health Statistics.csv"))
    print(f"Wczytano {len(df2)} wierszy z pliku Global Health Statistics.csv")
    print(f"Kolumny przed czyszczeniem: {df2.columns.tolist()}\n")

    # Ujednolicenie nazw kolumn
    df2.columns = [c.strip().replace(" ", "_").replace("%", "percent").replace("(", "").replace(")", "") for c in df2.columns]

    # Poprawne mapowanie kolumn
    rename_map = {
        "Prevalence_Rate_percent": "Prevalence Rate (%)",
        "Mortality_Rate_percent": "Mortality Rate (%)",
        "Healthcare_Access_percent": "Healthcare Access (%)",
        "Doctors_per_1000": "Doctors per 1000",
        "Recovery_Rate_percent": "Recovery Rate (%)",
        "Per_Capita_Income_USD": "Per Capita Income (USD)",
    }
    df2 = df2.rename(columns=rename_map)

    # Zachowujemy tylko wiersze z nazwą kraju
    df2 = df2.dropna(subset=["Country"])

    # Konwersja liczbowych kolumn
    num_cols = list(rename_map.values())
    for col in num_cols:
        if col in df2.columns:
            df2[col] = pd.to_numeric(df2[col], errors="coerce")

    # Usuwanie wierszy, gdzie wszystkie kluczowe wartości są puste
    df2 = df2.dropna(subset=[col for col in num_cols if col in df2.columns], how="all")

    # Usunięcie duplikatów
    df2 = df2.drop_duplicates(subset=["Country"], keep="first")

    print(f"Dane krajowe po czyszczeniu: {df2.shape[0]} wierszy, {df2.shape[1]} kolumn.")
    
    # KLUCZOWE: Zapisz plik do CSV
    output_path = os.path.join(CLEAN_DIR, "global_health_statistics_clean.csv")
    df2.to_csv(output_path, index=False)
    print(f"Zapisano: {output_path}\n")
    
    return df2

# ========================================
# 📊 GENEROWANIE RAPORTU JAKOŚCI DANYCH
# ========================================

def generate_data_quality_report(df_health, df_country):
    """
    Tworzy szczegółowy raport jakości danych dla obu zbiorów danych.
    Zapisuje wynik do pliku data_quality_report_clean.txt.
    """
    print("📊 Generowanie raportu jakości danych...")
    
    report_lines = []
    report_lines.append("=" * 80)
    report_lines.append("RAPORT JAKOŚCI DANYCH")
    report_lines.append("=" * 80)
    report_lines.append(f"Data wygenerowania: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("=" * 80)
    report_lines.append("")
    
    # ========================================
    # SEKCJA 1: DANE ZDROWOTNE (health_activity_clean.csv)
    # ========================================
    report_lines.append("1. DANE ZDROWOTNE (health_activity_clean.csv)")
    report_lines.append("-" * 80)
    report_lines.append(f"Liczba wierszy: {len(df_health)}")
    report_lines.append(f"Liczba kolumn: {len(df_health.columns)}")
    report_lines.append(f"Kolumny: {', '.join(df_health.columns.tolist())}")
    report_lines.append("")
    
    # Statystyki brakujących danych
    report_lines.append("Braki danych:")
    missing_health = df_health.isnull().sum()
    if missing_health.sum() == 0:
        report_lines.append("  ✓ Brak braków danych")
    else:
        for col, count in missing_health[missing_health > 0].items():
            pct = (count / len(df_health)) * 100
            report_lines.append(f"  - {col}: {count} ({pct:.2f}%)")
    report_lines.append("")
    
    # Statystyki duplikatów
    duplicates_health = df_health.duplicated().sum()
    report_lines.append(f"Duplikaty: {duplicates_health}")
    report_lines.append("")
    
    # Statystyki opisowe dla kluczowych kolumn numerycznych
    report_lines.append("Statystyki opisowe (wybrane kolumny):")
    numeric_cols_health = df_health.select_dtypes(include=[np.number]).columns.tolist()
    for col in numeric_cols_health[:5]:  # Pierwsze 5 kolumn numerycznych
        report_lines.append(f"  {col}:")
        report_lines.append(f"    Min: {df_health[col].min():.2f}")
        report_lines.append(f"    Max: {df_health[col].max():.2f}")
        report_lines.append(f"    Średnia: {df_health[col].mean():.2f}")
        report_lines.append(f"    Mediana: {df_health[col].median():.2f}")
    report_lines.append("")
    
    # ========================================
    # SEKCJA 2: DANE KRAJOWE (global_health_statistics_clean.csv)
    # ========================================
    report_lines.append("2. DANE KRAJOWE (global_health_statistics_clean.csv)")
    report_lines.append("-" * 80)
    report_lines.append(f"Liczba wierszy: {len(df_country)}")
    report_lines.append(f"Liczba kolumn: {len(df_country.columns)}")
    report_lines.append(f"Kolumny: {', '.join(df_country.columns.tolist())}")
    report_lines.append(f"Liczba unikalnych krajów: {df_country['Country'].nunique()}")
    report_lines.append("")
    
    # Statystyki brakujących danych
    report_lines.append("Braki danych:")
    missing_country = df_country.isnull().sum()
    if missing_country.sum() == 0:
        report_lines.append("  ✓ Brak braków danych")
    else:
        for col, count in missing_country[missing_country > 0].items():
            pct = (count / len(df_country)) * 100
            report_lines.append(f"  - {col}: {count} ({pct:.2f}%)")
    report_lines.append("")
    
    # Statystyki duplikatów
    duplicates_country = df_country.duplicated(subset=["Country"]).sum()
    report_lines.append(f"Duplikaty (kraj): {duplicates_country}")
    report_lines.append("")
    
    # Statystyki opisowe dla kluczowych kolumn numerycznych
    report_lines.append("Statystyki opisowe (wybrane kolumny):")
    numeric_cols_country = df_country.select_dtypes(include=[np.number]).columns.tolist()
    for col in numeric_cols_country:
        if df_country[col].notna().sum() > 0:  # Tylko jeśli są dane
            report_lines.append(f"  {col}:")
            report_lines.append(f"    Min: {df_country[col].min():.2f}")
            report_lines.append(f"    Max: {df_country[col].max():.2f}")
            report_lines.append(f"    Średnia: {df_country[col].mean():.2f}")
            report_lines.append(f"    Mediana: {df_country[col].median():.2f}")
    report_lines.append("")
    
    # ========================================
    # SEKCJA 3: PODSUMOWANIE JAKOŚCI
    # ========================================
    report_lines.append("3. PODSUMOWANIE JAKOŚCI DANYCH")
    report_lines.append("-" * 80)
    
    total_missing = missing_health.sum() + missing_country.sum()
    total_cells = (len(df_health) * len(df_health.columns)) + (len(df_country) * len(df_country.columns))
    completeness = ((total_cells - total_missing) / total_cells) * 100
    
    report_lines.append(f"Kompletność danych: {completeness:.2f}%")
    report_lines.append(f"Całkowita liczba brakujących wartości: {total_missing}")
    report_lines.append(f"Całkowita liczba duplikatów: {duplicates_health + duplicates_country}")
    report_lines.append("")
    
    # Ocena jakości
    if completeness >= 95 and (duplicates_health + duplicates_country) == 0:
        quality_score = "WYSOKA"
        report_lines.append(f"✓ Ocena jakości: {quality_score}")
        report_lines.append("  Dane są kompletne i gotowe do analizy.")
    elif completeness >= 85:
        quality_score = "ŚREDNIA"
        report_lines.append(f"⚠ Ocena jakości: {quality_score}")
        report_lines.append("  Dane wymagają monitorowania, ale są użyteczne.")
    else:
        quality_score = "NISKA"
        report_lines.append(f"✗ Ocena jakości: {quality_score}")
        report_lines.append("  Dane wymagają dodatkowego czyszczenia.")
    
    report_lines.append("")
    report_lines.append("=" * 80)
    report_lines.append("KONIEC RAPORTU")
    report_lines.append("=" * 80)
    
    # Zapisz raport do pliku
    report_path = os.path.join(CLEAN_DIR, "data_quality_report_clean.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    
    print(f"✓ Raport zapisany: {report_path}\n")
    return report_path

# ========================================
# 🚀 GŁÓWNE URUCHOMIENIE
# ========================================

if __name__ == "__main__":
    # Czyść dane zdrowotne
    df_health = clean_health_data()
    
    # Czyść dane krajowe i ZAPISZ wynik
    df_country = clean_country_data()

    generate_data_quality_report(df_health, df_country)

    # Teraz możesz bezpiecznie wczytać zapisany plik
    print("\nWeryfikacja zapisanych danych:")
    print("=" * 60)
    
    lifestyle_path = os.path.join(CLEAN_DIR, "global_health_statistics_clean.csv")
    df3 = pd.read_csv(lifestyle_path)
    
    print(f"\n📄 Plik: global_health_statistics_clean.csv")
    print(f"Kolumny: {df3.columns.tolist()}")
    print(f"\nInformacje o danych:")
    print(df3.info())
    print(f"\nPierwsze wiersze:")
    print(df3.head())
    print(f"\nUnikalne kraje ({df3['Country'].nunique()}):")
    print(df3["Country"].unique()[:10])
    print(f"\nŁączna liczba wierszy: {len(df3)}")

    print("\n✅ Czyszczenie danych zakończone!")
