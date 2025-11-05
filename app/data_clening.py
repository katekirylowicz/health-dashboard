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
# 🚀 GŁÓWNE URUCHOMIENIE
# ========================================

if __name__ == "__main__":
    # Czyść dane zdrowotne
    df_health = clean_health_data()
    
    # Czyść dane krajowe i ZAPISZ wynik
    df_country = clean_country_data()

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
