"""
run_local.py
------------
Uruchomienie aplikacji w środowisku lokalnym (development)
Użycie: python run_local.py
"""
import os
import sys

# Ustaw środowisko na development
os.environ['DASH_ENV'] = 'development'

# Dodaj katalog projektu do sys.path (jeśli potrzebne)
sys.path.insert(0, os.path.dirname(__file__))

from app.app import app
from app.config import get_config

if __name__ == '__main__':
    config = get_config()
    
    print("=" * 60)
    print("🚀 Uruchamianie Health Dashboard (DEVELOPMENT)")
    print("=" * 60)
    print(f"URL: http://{config.HOST}:{config.PORT}")
    print(f"Debug: {config.DEBUG}")
    print(f"Assets: {config.ASSETS_FOLDER}")
    print("=" * 60)
    print("\nNaciśnij Ctrl+C aby zatrzymać serwer\n")
    
    try:
        app.run(
            debug=config.DEBUG,
            host=config.HOST,
            port=config.PORT
        )
    except KeyboardInterrupt:
        print("\n\n👋 Serwer zatrzymany")
    except Exception as e:
        print(f"\nBłąd: {e}")
        import traceback
        traceback.print_exc()


from dash import Dash
import dash_bootstrap_components as dbc
from traitlets.config import application

# Inicjalizacja aplikacji Dash z motywem Bootstrap
app = Dash(__name__, 
           title="Health Data Dashboard",
           external_stylesheets=[dbc.themes.FLATLY],
           suppress_callback_exceptions=True,
           url_base_pathname='/interactive-health-dashboard/health-dashboard/')

# Załaduj layout (układ interfejsu)

# Uruchom aplikację
if __name__ == "__main__":
    print("\n" + "="*80)
    print("🚀 URUCHAMIANIE DASHBOARDU")
    print("="*80)
    print("📱 Otwórz przeglądarkę: http://127.0.0.1:8050/")
    print("="*80 + "\n")
    app.run(debug=True, host="127.0.0.1", port=8050)
