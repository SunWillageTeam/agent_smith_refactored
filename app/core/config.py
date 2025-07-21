# app/core/config.py
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
# Это делается один раз здесь и больше нигде в проекте
load_dotenv()

# --- Настройки API ---
DEEPSEEK_API_KEY_CHAT = os.getenv("DEEPSEEK_API_KEY") # Старый ключ для быстрых задач
DEEPSEEK_API_KEY_REASONER = "sk-62f0b636ac3a4650ba3e1926aa662b49" # Новый ключ для аналитики
YANDEX_MAPS_API_KEY = os.getenv("YANDEX_MAPS_API_KEY") # <--- ДОБАВИТЬ ЭТУ СТРОКУ
API_URL = "https://api.deepseek.com/v1" # <--- ИСПРАВЛЕНО

# --- Настройки Базы Данных (совместимы с вашим старым .env) ---
# Используем старые имена ключей из вашего .env, чтобы ничего не пришлось менять
DB_USER = os.getenv("username", "smith_user")
DB_PASSWORD = os.getenv("password", "123456_7")
DB_HOST = os.getenv("host", "localhost")
DB_PORT = os.getenv("port", "5432")
DB_NAME = os.getenv("database", "smith_db")

# Создаем единую строку подключения, которую будет использовать SQLAlchemy
DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# --- Системный промпт для AI ---
TASK_EXTRACTION_PROMPT_TEMPLATE = """
Ты — высокоэффективный ассистент-аналитик. Текущая дата: {current_date}.
Твоя задача — из сырой фразы и списка участников извлечь структурированную задачу.
Ответ должен быть ТОЛЬКО в формате JSON с ключами "action", "responsible_person", "deadline_human", "deadline_iso".

- "action": Суть задачи.
- "responsible_person": Найди в списке участников человека по имени/должности и укажи его ПОЛНУЮ должность и ФИО. Если не найден, верни null.
- "deadline_human": Срок, как он был сказан ("к среде", "через неделю"). Если нет, верни null.
- "deadline_iso": Рассчитанная дата в формате YYYY-MM-DD. Если не может быть рассчитана, верни null.

СПИСОК УЧАСТНИКОВ:
{participants_context}

ЗАДАЧА:
{task_text}

Пример 1 (Текущая дата 13.07.2025, Суббота):
Вход: "задача для Сергея отчет по продажам срок 1 неделя"
Выход:
{{
  "action": "Отчет по продажам",
  "responsible_person": "Директор локации Саргсян Сергей",
  "deadline_human": "срок 1 неделя",
  "deadline_iso": "2025-07-20"
}}

Пример 2 (Текущая дата 13.07.2025, Суббота):
Вход: "подготовить презентацию для Виолетты до вторника"
Выход:
{{
  "action": "Подготовить презентацию",
  "responsible_person": "Директор по маркетингу и рекламе Живых Виолетта Сергеевна",
  "deadline_human": "до вторника",
  "deadline_iso": "2025-07-15"
}}
"""