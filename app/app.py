"""
app.py
------
Główny plik aplikacji Dash
WAŻNE: Eksportuje zmienną 'server' dla Passenger WSGI
"""
import dash
import os
import sys
from dash import html

from app.config import get_config, check_data_files, IS_PRODUCTION

# Sprawdź czy dane są dostępne
check_data_files()

# Pobierz konfigurację
config = get_config()

sys.path.insert(0, os.path.dirname(__file__))

# Inicjalizacja aplikacji Dash (bez Bootstrap - używamy własnego CSS)
app = dash.Dash(
    __name__,
    suppress_callback_exceptions=True,
    assets_folder=str(config.ASSETS_FOLDER),
    requests_pathname_prefix=str(config.REQUESTS_PATHNAME_PREFIX)
)

# KLUCZOWE: eksport serwera Flask dla Passenger WSGI
application = app.server

# Ustawienia tytułu
app.title = "Health Data Dashboard"

# Import layoutu i callbacks (po inicjalizacji app!)
try:
    from app.layout import create_layout
    from app.callbacks import register_callbacks
    
    # Ustaw layout
    app.layout = create_layout()
    
    # Zarejestruj callbacks
    register_callbacks(app)
    
    print("✅ Layout i callbacks załadowane pomyślnie")
    
except ImportError as e:
    print(f"⚠️  Błąd importu: {e}")
    import traceback
    traceback.print_exc()
    
    # Fallback layout jeśli coś nie działa
    app.layout = html.Div([
        html.H1("⚠️ Błąd konfiguracji"),
        html.P(f"Nie można załadować layoutu: {e}"),
        html.P("Sprawdź logi aplikacji.")
    ], style={'textAlign': 'center', 'padding': '50px'})

# Informacja o środowisku
if __name__ != '__main__':
    print(f"🚀 Aplikacja uruchomiona w trybie: {'PRODUKCJA' if IS_PRODUCTION else 'DEVELOPMENT'}")
