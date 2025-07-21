# app/core/database.py
from sqlalchemy import create_engine, text
from app.core import config  # Импортируем наш модуль конфигурации
import pandas as pd

# Создаем "движок" для подключения к БД, используя строку из конфига.
# Этот 'engine' будет импортироваться во все модули, которым нужен доступ к БД.
try:
    engine = create_engine(config.DATABASE_URL)
    # Простая проверка соединения при старте
    with engine.connect() as connection:
        print("✅ Соединение с базой данных установлено успешно.")
except Exception as e:
    print(f"❌ КРИТИЧЕСКАЯ ОШИБКА: Не удалось подключиться к базе данных: {e}")
    engine = None

# Пример функции, которая использует этот engine.
# Мы перенесем ее в employee_service.py позже, но для наглядности она здесь.
def check_connection_and_get_version():
    """Проверяет соединение и возвращает версию PostgreSQL."""
    if engine is None:
        return "Нет соединения с БД"
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version()"))
            version = result.scalar()
            return version
    except Exception as e:
        return f"Ошибка при выполнении запроса: {e}"

# Выведем версию для проверки при запуске
# print(f"Версия PostgreSQL: {check_connection_and_get_version()}")