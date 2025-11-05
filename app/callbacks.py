"""
callbacks.py
------------
Logika interaktywna (callbacks) dla dashboard
"""
from dash.dependencies import Input, Output
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from dash import html

from app.config import HEALTH_ACTIVITY_FILE, LIFESTYLE_FILE

# Wczytanie danych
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

# Lista krajów z dodatkową opcją "Wszystkie"
countries_list = ["Wszystkie"] + sorted(countries_agg["Country"].unique())

def classify_health_status(df):
    """Klasyfikuje osoby według czynników ryzyka i grupy referencyjnej"""
    df = df.copy()

    # Czynniki ryzyka
    df['Risk_Overweight'] = (df['BMI'] >= 25).astype(int)
    df['Risk_Sleep_Deficiency'] = (df['Hours_of_Sleep'] < 6).astype(int)
    df['Risk_Low_Activity'] = (df['Exercise_Hours_per_Week'] < 1).astype(int)
    df['Risk_Smoking'] = (df['Smoker'] == 'Yes').astype(int)
    df['Risk_Alcohol'] = (df['Alcohol_Consumption_per_Week'] > 0).astype(int)
    
    # Grupa referencyjna (zdrowy styl życia)
    df['Healthy_Lifestyle'] = (
        (df['BMI'] >= 18.5) & (df['BMI'] < 25) &
        (df['Hours_of_Sleep'] >= 7) &
        (df['Exercise_Hours_per_Week'] >= 3) &
        (df['Smoker'] == 'No') &
        (df['Alcohol_Consumption_per_Week'] == 0)
    ).astype(int)

    # Choroby
    df['Has_Diabetes'] = (df['Diabetic'] == 'Yes').astype(int)
    df['Has_Heart_Disease'] = (df['Heart_Disease'] == 'Yes').astype(int)

    return df

def calculate_disease_prevalence(df, risk_column, disease_columns):
    """Oblicza częstość występowania chorób dla danego czynnika ryzyka"""
    risk_group = df[df[risk_column] == 1]

    if len(risk_group) == 0:
        return {disease: 0 for disease in disease_columns}

    prevalence = {}
    for disease in disease_columns:
        prevalence[disease] = (risk_group[disease].sum() / len(risk_group)) * 100

    return prevalence

def calculate_all_risks(df):
    """Oblicza częstość chorób dla wszystkich czynników ryzyka"""
    disease_columns = ['Has_Diabetes', 'Has_Heart_Disease']
    disease_labels = ['Cukrzyca', 'Choroba serca']

    risk_factors = {
        'Risk_Overweight': 'Nadwaga (BMI ≥25)',
        'Risk_Sleep_Deficiency': 'Niedobór snu (<6h)',
        'Risk_Low_Activity': 'Niska aktywność (<1h/tydz)',
        'Risk_Smoking': 'Palenie',
        'Risk_Alcohol': 'Spożycie alkoholu',
        'Healthy_Lifestyle': 'Zdrowy styl życia ✓'
    }

    results = []

    for risk_col, risk_label in risk_factors.items():
        prevalence = calculate_disease_prevalence(df, risk_col, disease_columns)
        n_people = df[df[risk_col] == 1].shape[0]

        for disease_col, disease_label in zip(disease_columns, disease_labels):
            results.append({
                'Czynnik_ryzyka': risk_label,
                'Choroba': disease_label,
                'Procent': prevalence[disease_col],
                'N_osób': n_people
            })

    return pd.DataFrame(results)

def register_callbacks(app):
    """Rejestruje wszystkie callbacks w aplikacji"""

    # =================================================================
    #  SEKCJA: ANALIZA RYZYK ZDROWOTNYCH
    # =================================================================
    @app.callback(
        [Output("risk-factors-chart", "figure"),
         Output("healthy-lifestyle-chart", "figure"),
         Output("risk-statistics", "children")],
        [Input("gender-dropdown", "value")]
    )
    def update_risk_analysis(_):
        """Aktualizuje wykresy i statystyki analizy ryzyk zdrowotnych"""

        # Przygotowanie danych
        df = individual_df.copy()
        df_classified = classify_health_status(df)
        results_df = calculate_all_risks(df_classified)

        # Podział na grupy
        risk_data = results_df[results_df['Czynnik_ryzyka'] != 'Zdrowy styl życia ✓']
        healthy_data = results_df[results_df['Czynnik_ryzyka'] == 'Zdrowy styl życia ✓']

        disease_colors = {
            'Cukrzyca': '#e74c3c',
            'Choroba serca': '#e67e22',
        }

        # === WYKRES 1: CZYNNIKI RYZYKA ===
        fig_risk = go.Figure()

        risk_factors = risk_data['Czynnik_ryzyka'].unique()

        for disease in ['Cukrzyca', 'Choroba serca']:
            disease_data = risk_data[risk_data['Choroba'] == disease]

            fig_risk.add_trace(go.Scatter(
                x=risk_factors,
                y=disease_data['Procent'].values,
                mode='lines+markers',
                name=disease,
                line=dict(color=disease_colors[disease], width=3),
                marker=dict(size=12, symbol='circle'),
                hovertemplate=(
                    f'<b>{disease}</b><br>' +
                    'Czynnik: %{x}<br>' +
                    'Występowanie: %{y:.1f}%<br>' +
                    '<extra></extra>'
                )
            ))

        fig_risk.update_layout(
            title={
                'text': 'Występowanie chorób<br><sub style="font-size: 10px;">u osób z czynnikami ryzyka</sub>',
                'x': 0.5,
                'y': 0.95,
                'yanchor': 'top',
                'pad': {"l": 10, 'r': 10, 't': 10, 'b': 10, },
                'xanchor': 'center',
                'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'}
            },
            yaxis=dict(
                title='Występowanie choroby (%)',
                title_font=dict(size=12, color='white'),
                tickfont=dict(size=10, color='white'),
                gridcolor='rgba(255,255,255,0.1)',
                range=[0, max(risk_data['Procent'].max() * 1.1, 10)]
            ),
            plot_bgcolor='#0b1736',
            paper_bgcolor='#0b1736',
            font=dict(color='white'),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.60,
                xanchor="center",
                x=0.5,
                title='',
                font=dict(size=11, color='white'),
                bgcolor='rgba(11, 23, 54, 0.8)',
                bordercolor='white',
                borderwidth=1
            ),
            hovermode='closest',
            height=500,
            margin=dict(l=60, r=40, t=80, b=180)
        )

        # === WYKRES 2: ZDROWY STYL ŻYCIA ===
        fig_healthy = go.Figure()

        for disease in ['Cukrzyca', 'Choroba serca']:
            disease_data = healthy_data[healthy_data['Choroba'] == disease]

            fig_healthy.add_trace(go.Bar(
                x=[disease],
                y=disease_data['Procent'].values,
                name=disease,
                marker=dict(
                    color=disease_colors[disease],
                    line=dict(color='white', width=2)
                ),
                text=[f"{val:.1f}%" for val in disease_data['Procent'].values],
                textposition='outside',
                textfont=dict(size=14, color='white', family='Arial Black'),
                hovertemplate=(
                    f'<b>{disease}</b><br>' +
                    'Występowanie: %{y:.1f}%<br>' +
                    f"Liczba osób: {healthy_data[healthy_data['Choroba'] == disease]['N_osób'].values[0]}<br>" +
                    '<extra></extra>'
                )
            ))

        n_healthy = healthy_data['N_osób'].iloc[0] if len(healthy_data) > 0 else 0

        fig_healthy.update_layout(
            title={
                'text': f'Występowanie chorób - zdrowy styl życia<br>' +
                        f'<sub style="font-size: 9px;">n={n_healthy} osób | BMI: 18.5-24.9 | Sen: ≥7h |<BR> |Aktywność: ≥3h/tydz | Niepalący |<BR>| Brak alkoholu</sub>',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'},
                'y': 0.95,
                'yanchor': 'top',
                'pad': {'l': 10, 'r': 10, 't': 10, 'b': 10}
            },
            xaxis=dict(
                title='Typ choroby',
                title_font=dict(size=12, color='white'),
                tickfont=dict(size=11, color='white'),
                gridcolor='rgba(255,255,255,0.1)'
            ),
            yaxis=dict(
                title='Występowanie choroby (%)',
                title_font=dict(size=12, color='white'),
                tickfont=dict(size=10, color='white'),
                gridcolor='rgba(255,255,255,0.1)',
                range=[0, max(healthy_data['Procent'].max() * 1.3, 5)]
            ),
            plot_bgcolor='#0b1736',
            paper_bgcolor='#0b1736',
            font=dict(color='white'),
            showlegend=False,
            hovermode='closest',
            height=500,
            margin=dict(l=60, r=40, t=140, b=80)
        )

        # === STATYSTYKI ===
        stats_cards = []

        for disease in ['Cukrzyca', 'Choroba serca']:
            disease_risk = risk_data[risk_data['Choroba'] == disease].sort_values('Procent', ascending=False)
            healthy_val = healthy_data[healthy_data['Choroba'] == disease]['Procent'].values[0]

            if len(disease_risk) > 0:
                worst = disease_risk.iloc[0]
                increase = worst['Procent'] - healthy_val
                increase_pct = (increase / healthy_val * 100) if healthy_val > 0 else 0

                # Kolory w zależności od wzrostu ryzyka
                if increase_pct > 200:
                    color_class = "stat-card-danger"
                elif increase_pct > 100:
                    color_class = "stat-card-warning"
                else:
                    color_class = "stat-card-info"

                stats_cards.append(
                    html.Div([
                        html.H3(disease, className="stat-disease"),
                        html.P([
                            html.Strong("Najwyższe ryzyko: "),
                            worst['Czynnik_ryzyka']
                        ], className="stat-risk"),
                        html.P([
                            html.Span(f"{worst['Procent']:.1f}%", className="stat-value-large"),
                            html.Span(f" (zdrowy: {healthy_val:.1f}%)", className="stat-baseline")
                        ], className="stat-comparison"),
                        html.P([
                            html.Span(f"↑ {increase:+.1f}pp", className="stat-increase"),
                            html.Span(f" ({increase_pct:+.0f}%)", className="stat-increase-pct")
                        ], className="stat-change")
                    ], className=f"stat-card {color_class}")
                )

        statistics_div = html.Div(stats_cards, className="stats-grid")

        return fig_risk, fig_healthy, statistics_div

    # =================================================================
    #  DANE INDYWIDUALNE
    # =================================================================
    @app.callback(
        [Output("bmi-distribution", "figure"),
         Output("steps-vs-sleep", "figure"),
         Output("health-conditions", "figure")],
        [Input("age-group-dropdown", "value"),
         Input("gender-dropdown", "value")]
    )
    def update_individual_charts(age_group, gender):
        df = individual_df.copy()

        # Filtr wieku
        if age_group != "all":
            age_ranges = {
                "18-25": (18, 25),
                "26-35": (26, 35),
                "36-45": (36, 45),
                "46-55": (46, 55),
                "56-65": (56, 65),
                "66-70": (66, 70),
                "71+": (71, 120)
            }
            min_age, max_age = age_ranges[age_group]
            df = df[(df["Age"] >= min_age) & (df["Age"] <= max_age)]

        # Filtr płci
        if gender != "all":
            df = df[df["Gender"] == gender]

        # Definicja stałych kolorów dla płci
        color_map = {"Male": "#636EFA", "Female": "#FFC0CB"}

        # Histogram BMI
        fig_bmi = px.histogram(df, x="BMI", color="Gender",
                               nbins=25,
                               color_discrete_map=color_map,
                               labels={"BMI": "Wskaźnik masy ciała (BMI)", "Gender": "Płeć"})

        n_total = len(df)

        fig_bmi.update_layout(
            title={
                'text': (
                    f"Rozkład wskaźnika masy ciała (BMI)<br>"
                    f"<sub style='font-size: 10px;'>n={n_total} osób "
                    f"| Zakres BMI: 10–50 | Jednostka: kg/m²</sub><BR> <BR>"
                ),
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'},
                'y': 0.95,
                'yanchor': 'top',
                'pad': {'l': 20, 'r': 20, 't': 20, 'b': 60}
            },
            paper_bgcolor="#0b1736",
            plot_bgcolor="#0b1736",
            font=dict(color="white"),
            title_font=dict(color="white"),
            hoverlabel=dict(bgcolor="white", font_color="black"),
            margin=dict(l=60, r=60, t=70, b=60)
        )

        fig_bmi.add_vline(x=18.5, line_dash="dash", line_color="yellow", 
                          annotation_text="Niedowaga", annotation_position="top left")
        fig_bmi.add_vline(x=25, line_dash="dash", line_color="red", 
                          annotation_text="Nadwaga", annotation_position="top right")

        # Ruch vs Sen
        fig_steps = px.scatter(df, x="Daily_Steps", y="Hours_of_Sleep",
                               color="Gender",
                               size="Exercise_Hours_per_Week",
                               color_discrete_map=color_map,
                               title="Aktywność fizyczna vs Sen",
                               labels={
                                   "Daily_Steps": "Kroki dziennie",
                                   "Hours_of_Sleep": "Godziny snu",
                                   "Exercise_Hours_per_Week": "Ćwiczenia (h/tydz)",
                                   "Gender": "Płeć"
                               })

        fig_steps.update_layout(
            title={
                'text': (
                    f"Aktywność fizyczna a sen<br>"
                    f"<sub style='font-size: 10px;'>n={n_total} osób | Kolor: płeć | <BR>"
                    f"Rozmiar punktu: godziny ćwiczeń tygodniowo | <BR>"
                    f"Zakres snu: 0–12h | Kroki: 0–25 000</sub><BR><BR><BR><BR>"
                ),
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'},
                'y': 1,
                'yanchor': 'top',
                'pad': {'l': 20, 'r': 20, 't': 20, 'b': 90}
            },
            paper_bgcolor="#0b1736",
            plot_bgcolor="#0b1736",
            font=dict(color="white"),
            title_font=dict(color="white"),
            hoverlabel=dict(bgcolor="white", font_color="black"),
            margin=dict(l=60, r=60, t=190, b=90),
            legend=dict(
                title="Płeć",
                orientation="h",
                yanchor="bottom",
                y=-0.45,
                xanchor="center",
                x=0.5
            )
        )

        # Problemy zdrowotne
        health_stats = pd.DataFrame({
            "Kondycja": ["Cukrzyca", "Choroba serca"],
            "Procent": [
                (df["Diabetic"] == "Yes").mean() * 100,
                (df["Heart_Disease"] == "Yes").mean() * 100,
            ]
        })

        fig_health = px.bar(
            health_stats,
            x="Kondycja",
            y="Procent",
            color="Procent",
            color_continuous_scale="Reds",
            labels={
                "Procent": "Procent populacji",
                "Kondycja": "Typ choroby"
            }
        )

        fig_health.update_layout(
            title={
                'text': (
                    f"Występowanie problemów zdrowotnych<br>"
                    f"<sub style='font-size:10px;'>"
                    f" Kolor: natężenie problemu zdrowotnego (%)<br>"
                    f"Dane: analiza występowania chorób przewlekłych w populacji</sub>"
                ),
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'},
                'y': 1,
                'yanchor': 'top',
                'pad': {'l': 20, 'r': 20, 't': 30, 'b': 30}
            },
            paper_bgcolor="#0b1736",
            plot_bgcolor="#0b1736",
            font=dict(color="white"),
            title_font=dict(color="white"),
            hoverlabel=dict(bgcolor="white", font_color="black"),
            margin=dict(l=60, r=60, t=140, b=70),
            coloraxis_colorbar=dict(
                title=dict(
                    text="Udział populacji (%)",
                    side="top",
                    font=dict(color="white", size=11)
                ),
                orientation='h',
                yanchor='bottom',
                y=-0.80,
                xanchor='center',
                x=0.5,
                len=0.7,
                thickness=12,
                tickfont=dict(color="white")
            ),
            xaxis=dict(
                title="Typ choroby",
                showgrid=False,
                tickangle=-20
            ),
            yaxis=dict(
                title="Procent populacji",
                showgrid=True,
                gridcolor="rgba(255,255,255,0.1)"
            )
        )

        return fig_bmi, fig_steps, fig_health

    # =================================================================
    #  DANE W PODZIALE NA KRAJE
    # =================================================================
    @app.callback(
        [Output("world-map", "figure"),
         Output("mortality-healthcare", "figure"),
         Output("income-doctors", "figure")],
        [Input("country-dropdown", "value")]
    )
    def update_country_charts(selected_country):
        df = countries_agg.copy()

        # === Mapa świata ===
        if selected_country != "Wszystkie" and selected_country in df["Country"].values:
            df_map = df.copy()
            df_map['Healthcare_Display'] = df_map.apply(
                lambda row: row['Healthcare Access (%)'] if row['Country'] == selected_country else None,
                axis=1
            )

            fig_map = px.choropleth(
                df_map,
                locations="Country",
                locationmode="country names",
                color="Healthcare_Display",
                color_continuous_scale="RdYlGn",
                range_color=[df['Healthcare Access (%)'].min(), df['Healthcare Access (%)'].max()],
                hover_name="Country",
                hover_data={"Country": False, "Healthcare Access (%)": True, "Healthcare_Display": False}
            )

            fig_map.update_layout(
                title={
                    'text': (
                        f"Dostęp do opieki zdrowotnej (%)<br>"
                        f"<sub style='font-size:10px;'>"
                        f"{selected_country if selected_country != 'Wszystkie' else 'Wszystkie kraje'}"
                        f"</sub>"
                    ),
                    'x': 0.5,
                    'xanchor': 'center',
                    'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'},
                    'y': 0.95,
                    'yanchor': 'top',
                    'pad': {'l': 20, 'r': 20, 't': 30, 'b': 10}
                },
                height=500,
                dragmode=False,
                geo=dict(
                    projection_type='natural earth',
                    showland=True,
                    showcountries=True
                ),
                coloraxis_colorbar=dict(
                    title=dict(text="Dostęp do opieki (%)", side="top"),
                    orientation='h',
                    yanchor='bottom',
                    y=-0.35,
                    xanchor='center',
                    x=0.5,
                    len=0.75,
                    thickness=15
                )
            )

            df_others = df_map[df_map['Country'] != selected_country]
            for _, row in df_others.iterrows():
                fig_map.add_trace(
                    {
                        'type': 'choropleth',
                        'locations': [row['Country']],
                        'locationmode': 'country names',
                        'z': [0],
                        'colorscale': [[0, '#888888'], [1, '#888888']],
                        'showscale': False,
                        'hovertemplate': f"<b>{row['Country']}</b><br>Healthcare Access: {row['Healthcare Access (%)']}%<extra></extra>"
                    }
                )

        else:
            fig_map = px.choropleth(
                df,
                locations="Country",
                locationmode="country names",
                color="Healthcare Access (%)",
                color_continuous_scale="RdYlGn",
                range_color=[df['Healthcare Access (%)'].min(), df['Healthcare Access (%)'].max()],
                hover_name="Country",
                hover_data={"Country": False, "Healthcare Access (%)": True}
            )

            fig_map.update_layout(
                title={
                    'text': (
                        f"Dostęp do opieki zdrowotnej (%)<br>"
                        f"<sub style='font-size:10px;'>"
                        f"{'Wszystkie kraje'}"
                        f"</sub>"
                    ),
                    'x': 0.5,
                    'xanchor': 'center',
                    'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'},
                    'y': 0.95,
                    'yanchor': 'top',
                    'pad': {'l': 20, 'r': 20, 't': 30, 'b': 10}
                },
                height=500,
                dragmode=False,
                geo=dict(
                    projection_type='natural earth',
                    showland=True,
                    showcountries=True
                ),
                coloraxis_colorbar=dict(
                    title=dict(text="Dostęp do opieki (%)", side="top"),
                    orientation='h',
                    yanchor='bottom',
                    y=-0.20,
                    xanchor='center',
                    x=0.5,
                    len=0.75,
                    thickness=15
                )
            )

        fig_map.update_geos(
            projection_scale=1,
            center=dict(lat=0, lon=0)
        )

        # === Śmiertelność vs Dostęp do opieki zdrowotnej ===
        plot_df = df if selected_country == "Wszystkie" else df[df["Country"] == selected_country]
        fig_mortality = px.scatter(
            plot_df,
            x="Healthcare Access (%)",
            y="Mortality Rate (%)",
            size="Prevalence Rate (%)",
            color="Mortality Rate (%)",
            color_continuous_scale="Reds",
            hover_name="Country",
            hover_data={"Country": False},
            labels={
                "Healthcare Access (%)": "Dostęp do opieki (%)",
                "Mortality Rate (%)": "Śmiertelność (%)",
                "Prevalence Rate (%)": "Częstość chorób (%)"
            }
        )

        fig_mortality.update_layout(
            title={
                'text': (
                    f"Śmiertelność vs dostęp do opieki zdrowotnej<br>"
                    f"<sub style='font-size:10px;'>"
                    f"{selected_country if selected_country != 'Wszystkie' else 'Wszystkie kraje'}"
                    f"</sub>"
                ),
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'},
                'y': 0.95,
                'yanchor': 'top',
                'pad': {'l': 20, 'r': 20, 't': 20, 'b': 20}
            },
            paper_bgcolor="#0b1736",
            plot_bgcolor="#0b1736",
            font=dict(color="white"),
            title_font=dict(color="white"),
            hoverlabel=dict(bgcolor="white", font_color="black"),
            margin=dict(l=60, r=60, t=160, b=90),
            coloraxis_colorbar=dict(
                title=dict(text="Śmiertelność (%)", side="top"),
                orientation='h',
                yanchor='bottom',
                y=-0.85,
                xanchor='center',
                x=0.5,
                len=0.75,
                thickness=15
            )
        )

        # === Dochód per capita vs Lekarze ===
        fig_income = px.scatter(
            plot_df,
            x="Per Capita Income (USD)",
            y="Doctors per 1000",
            color="Recovery Rate (%)",
            color_continuous_scale="Viridis",
            hover_name="Country",
            hover_data={"Country": False},
            labels={
                "Per Capita Income (USD)": "Dochód per capita (USD)",
                "Doctors per 1000": "Lekarze na 1000 mieszkańców",
                "Recovery Rate (%)": "Wskaźnik wyzdrowień (%)"
            }
        )

        fig_income.update_traces(marker=dict(size=12))

        fig_income.update_layout(
            title={
                'text': (
                    f"Dochód per capita vs liczba lekarzy<br>"
                    f"<sub style='font-size:10px;'>"
                    f"{selected_country if selected_country != 'Wszystkie' else 'Wszystkie kraje'}"
                    f"</sub>"
                ),
                'x': 0.5,
                'xanchor': 'center',
                'y': 0.95,
                'yanchor': 'top',
                'font': {'size': 15, 'color': 'white', 'family': 'Arial Black'},
                'pad': {'l': 20, 'r': 20, 't': 30, 'b': 10}
            },
            paper_bgcolor="#0b1736",
            plot_bgcolor="#0b1736",
            font=dict(color="white"),
            title_font=dict(color="white"),
            hoverlabel=dict(bgcolor="white", font_color="black"),
            margin=dict(l=60, r=60, t=120, b=80),
            coloraxis_colorbar=dict(
                title=dict(text="Wskaźnik wyzdrowień (%)", side="top"),
                orientation='h',
                yanchor='bottom',
                y=-0.65,
                xanchor='center',
                x=0.5,
                len=0.75,
                thickness=15
            )
        )

        # Ciemny motyw wykresów
        for fig in [fig_map, fig_mortality, fig_income]:
            fig.update_layout(
                paper_bgcolor="#0b1736",
                plot_bgcolor="#0b1736",
                font=dict(color="white"),
                title_font=dict(color="white"),
                hoverlabel=dict(bgcolor="white", font_color="black")
            )

        return fig_map, fig_mortality, fig_income

    print("Callbacks zarejestrowane pomyślnie")
