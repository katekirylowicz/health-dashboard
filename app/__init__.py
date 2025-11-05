# app/__init__.py
"""
Inicjalizacja aplikacji 'app'
--------------------------------
Ładuje konfigurację, dane i eksportuje obiekty używane przez inne moduły.
"""

from app.config import get_config

# Wczytaj konfigurację aplikacji
config = get_config()

# Można też zaimportować kluczowe funkcje (opcjonalnie)
from app.layout import create_layout
from app.callbacks import register_callbacks

__all__ = ["config", "create_layout", "register_callbacks"]
