# app/main.py
from nicegui import ui

# --- Импорт страниц из модуля UI ---
from app.ui import main_page
from app.ui import meeting_page
from app.ui import dealership_map

# --- Запуск приложения ---
ui.run(
    title='Агент Смит v2.0',
    reload=True,
    port=8080,
)
