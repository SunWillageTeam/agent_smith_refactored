# app/services/analytics_service.py
import json
from openai import AsyncOpenAI
from app.core import config, prompts

client = AsyncOpenAI(api_key=config.DEEPSEEK_API_KEY_REASONER, base_url=config.API_URL) if config.DEEPSEEK_API_KEY_REASONER else None

async def get_chat_response(query: str, context: dict) -> str:
    """
    ПОЛНАЯ ВЕРСИЯ: Использует 'deepseek-reasoner' для глубокого анализа.
    На каждом шаге использует ПОЛНЫЙ контекст данных из карточки.
    """
    if not client: return "Ошибка: Клиент для аналитики не инициализирован."
    
    # Преобразуем полный контекст в строку один раз для передачи в промпты
    context_json_string = json.dumps(context, indent=2, ensure_ascii=False)

    try:
        # Шаг 1: Извлечение фактов (остается как есть, для краткости)
        facts_prompt = prompts.ANALYTICS_PROMPTS["EXTRACT_FACTS"]
        facts_response = await client.chat.completions.create(
            model="deepseek-reasoner",
            messages=[
                {"role": "system", "content": facts_prompt},
                {"role": "user", "content": f"JSON ДАННЫЕ:\n{context_json_string}\n\nВОПРОС:\n{query}"}
            ],
            temperature=0.1, timeout=90.0
        )
        extracted_facts = facts_response.choices[0].message.content

        # ---> ИСПРАВЛЕНИЕ: НА ШАГ 2 ПЕРЕДАЕМ ПОЛНЫЙ КОНТЕКСТ, А НЕ ТОЛЬКО ФАКТЫ <---
        analysis_prompt = prompts.ANALYTICS_PROMPTS["SYNTHESIZE_ANALYSIS"]
        analysis_response = await client.chat.completions.create(
            model="deepseek-reasoner",
            messages=[
                {"role": "system", "content": analysis_prompt},
                # Передаем и вопрос, и ПОЛНЫЙ JSON с данными
                {"role": "user", "content": f"ИСХОДНЫЙ ВОПРОС:\n{query}\n\nПОЛНЫЕ ДАННЫЕ СОТРУДНИКА (JSON):\n{context_json_string}"}
            ],
            temperature=0.7, timeout=120.0
        )
        analysis_text = analysis_response.choices[0].message.content

        # ---> ИСПРАВЛЕНИЕ: НА ШАГ 3 ТОЖЕ ПЕРЕДАЕМ ПОЛНЫЙ КОНТЕКСТ <---
        risk_prompt = prompts.ANALYTICS_PROMPTS["RISK_ASSESS"]
        risk_response = await client.chat.completions.create(
            model="deepseek-reasoner",
            messages=[
                {"role": "system", "content": risk_prompt},
                # Передаем ПОЛНЫЙ JSON с данными
                {"role": "user", "content": f"ПОЛНЫЕ ДАННЫЕ СОТРУДНИКА (JSON):\n{context_json_string}"}
            ],
            temperature=0.3, timeout=90.0
        )
        risk_text = risk_response.choices[0].message.content
        
        return f"{analysis_text}\n\n---\n\n{risk_text}"
    except Exception as e:
        return f"Произошла ошибка при обращении к 'reasoner': {type(e).__name__}: {e}"