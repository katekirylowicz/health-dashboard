"""
layout.py
---------
"""
import dash_bootstrap_components as dbc
from dash import html, dcc
import pandas as pd
from pathlib import Path

from app.config import HEALTH_ACTIVITY_FILE, LIFESTYLE_FILE

def load_data():
    """Wczytaj dane z plików"""
    try:
        individual_df = pd.read_csv(HEALTH_ACTIVITY_FILE)
        countries_df = pd.read_csv(LIFESTYLE_FILE)
        
        # Agregacja danych krajowych
        countries_agg = countries_df.groupby("Country").agg({
            "Prevalence Rate (%)": "mean",
            "Mortality Rate (%)": "mean",
            "Healthcare Access (%)": "mean",
            "Doctors per 1000": "mean",
            "Recovery Rate (%)": "mean",
            "Per Capita Income (USD)": "mean"
        }).reset_index()
        
        return individual_df, countries_df, countries_agg
    except FileNotFoundError as e:
        print(f"⚠️  Błąd wczytywania danych: {e}")
        return None, None, None

def create_layout():
    """Tworzy layout aplikacji - single page"""
    
    individual_df, countries_df, countries_agg = load_data()
    
    # Jeśli brak danych - pokaż komunikat
    if individual_df is None or countries_df is None:
        return html.Div([
            dbc.Container([
                dbc.Alert([
                    html.H4("⚠️ Brak danych", className="alert-heading"),
                    html.P("Nie można wczytać plików danych."),
                    html.Hr(),
                    html.P("Uruchom: python app/data_cleaning.py", className="mb-0"),
                ], color="warning")
            ])
        ])
    
    # Lista krajów
    countries_list = ["Wszystkie"] + sorted(countries_agg["Country"].unique())
    
    # Layout główny - SINGLE PAGE
    layout = html.Div([
        # Header
        html.H1("Health Data Dashboard", className="title"),

        # ======================== SEKCJA 0: ANALIZA RYZYK ZDROWOTNYCH ========================
        html.Div([
            html.H2("Analiza czynników ryzyka zdrowotnego", className="section-title risk-title"),
            
            html.Div([
                html.P([
                    "Porównanie występowania chorób u osób z czynnikami ryzyka vs zdrowy styl życia.",
                    html.Br(),
                    html.Strong("Czynniki ryzyka: "),
                    "Nadwaga (BMI≥25) | Niedobór snu (<6h) | Niska aktywność (<1h/tydz) | Palenie | Alkohol",
                    html.Br(),
                    html.Strong("Zdrowy styl życia: "),
                    "BMI 18.5-24.9 | Sen ≥7h | Aktywność ≥3h/tydz | Niepalący | Brak alkoholu"
                ], className="info-text")
            ], className="info-box"),

            html.Div([
                html.Div([
                    dcc.Graph(id="risk-factors-chart", className="shadow-graph")
                ], className="risk-chart-left"),
                
                html.Div([
                    dcc.Graph(id="healthy-lifestyle-chart", className="shadow-graph")
                ], className="risk-chart-right")
            ], className="risk-charts-row"),
            
            # Statystyki podsumowujące
            html.Div([
                html.Div(id="risk-statistics", className="statistics-box")
            ], className="stats-container")
            
        ], className="section risk-section"),

        # ======================== SEKCJA 1: DANE INDYWIDUALNE ========================
        html.Div([
            html.H2("👤 Analiza danych indywidualnych", className="section-title"),

            html.Div([
                html.Div([
                    html.Label("Wybierz grupę wiekową:", className="label"),
                    dcc.Dropdown(
                        id="age-group-dropdown",
                        options=[
                            {"label": "18-25", "value": "18-25"},
                            {"label": "26-35", "value": "26-35"},
                            {"label": "36-45", "value": "36-45"},
                            {"label": "46-55", "value": "46-55"},
                            {"label": "56-65", "value": "56-65"},
                            {"label": "66-70", "value": "66-70"},
                            {"label": "71+", "value": "71+"},
                            {"label": "Wszystkie", "value": "all"}
                        ],
                        value="all", 
                        clearable=False
                    )
                ], className="dropdown-box"),

                html.Div([
                    html.Label("Wybierz płeć:", className="label"),
                    dcc.Dropdown(
                        id="gender-dropdown",
                        options=[
                            {"label": "Wszystkie", "value": "all"},
                            {"label": "Mężczyźni", "value": "Male"},
                            {"label": "Kobiety", "value": "Female"}
                        ],
                        value="all", 
                        clearable=False
                    )
                ], className="dropdown-box")
            ], className="dropdown-row"),

            html.Div([
                dcc.Graph(id="bmi-distribution", className="shadow-graph"),
                dcc.Graph(id="steps-vs-sleep", className="shadow-graph"),
                dcc.Graph(id="health-conditions", className="shadow-graph")
            ])
        ], className="section dark"),

        # ======================== SEKCJA 2: DANE KRAJOWE ========================
        html.Div([
            html.H2("🌍 Analiza danych dla poszczególnych krajów", className="section-title"),

            html.Div([
                html.Label("Wybierz kraj:", className="label"),
                dcc.Dropdown(
                    id="country-dropdown",
                    options=[{"label": c, "value": c} for c in countries_list],
                    value="Wszystkie",
                    clearable=False
                )
            ], className="country-select"),

            html.Div([
                dcc.Graph(id="world-map", className="shadow-graph"),
                dcc.Graph(id="mortality-healthcare", className="shadow-graph"),
                dcc.Graph(id="income-doctors", className="shadow-graph")
            ])
        ], className="section dark")
    ])
    
    return layout
