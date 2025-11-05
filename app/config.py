"""
config.py
---------
Konfiguracja aplikacji - różne ustawienia dla dev/prod
"""
import os
from pathlib import Path

# Bazowy katalog projektu
BASE_DIR = Path(__file__).resolve().parent.parent

# Środowisko (dev/production)
ENV = os.environ.get('DASH_ENV', 'development')
IS_PRODUCTION = ENV == 'production'

# Ścieżki do danych
DATA_DIR = BASE_DIR / "data"
DATA_CLEAN_DIR = DATA_DIR / "clean"

# Pliki danych
HEALTH_ACTIVITY_FILE = DATA_CLEAN_DIR / "health_activity_clean.csv"
LIFESTYLE_FILE = DATA_CLEAN_DIR / "global_health_statistics_clean.csv"

# Konfiguracja serwera
class Config:
    """Bazowa konfiguracja"""
    DEBUG = False
    HOST = '0.0.0.0'
    PORT = 8050
    ASSETS_FOLDER = BASE_DIR / "app" / "assets"
    REQUESTS_PATHNAME_PREFIX = '/'
    
class DevelopmentConfig(Config):
    """Konfiguracja dla środowiska developerskiego"""
    DEBUG = True
    HOST = '127.0.0.1'
    PORT = 8050

class ProductionConfig(Config):
    """Konfiguracja dla środowiska produkcyjnego"""
    DEBUG = False
    HOST = '0.0.0.0'
    PORT = 8050
    REQUESTS_PATHNAME_PREFIX = '/health-dashboard/'

# Wybór konfiguracji na podstawie środowiska
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

def get_config():
    """Zwraca odpowiednią konfigurację"""
    return config.get(ENV, config['default'])

# Sprawdzenie czy pliki danych istnieją
def check_data_files():
    """Sprawdza czy wymagane pliki danych istnieją"""
    files_to_check = [
        HEALTH_ACTIVITY_FILE,
        LIFESTYLE_FILE
    ]
    
    missing_files = []
    for file_path in files_to_check:
        if not file_path.exists():
            missing_files.append(str(file_path))
    
    if missing_files:
        print("MISSING DATA FILES:")
        for file in missing_files:
            print(f"   - {file}")
        print("\nRun: python scripts/get_data.py")
        return False
    
    print("All data files available")
    return True
