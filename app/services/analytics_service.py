# app/services/analytics_service.py
import json
from openai import AsyncOpenAI
from app.core import config, prompts

# Инициализируем отдельный клиент для 'reasoner' с новым ключом
client = None
if config.DEEPSEEK_API_KEY_REASONER:
    client = AsyncOpenAI(
        api_key=config.DEEPSEEK_API_KEY_REASONER,
        base_url=config.API_URL
    )
else:
    print("⚠️ ПРЕДУПРЕЖДЕНИЕ: Ключ для REASONER не найден. Аналитика в карточке не будет работать.")

async def get_chat_response(query: str, context: dict) -> str:
    """
    Получает развернутый аналитический ответ от 'reasoner'.
    Использует 3-х шаговый промптинг: Извлечение -> Синтез -> Оценка рисков.
    """
    if not client:
        return "Ошибка: Клиент для аналитики не инициализирован."

    try:
        # Шаг 1: Извлечение фактов
        facts_prompt = prompts.ANALYTICS_PROMPTS["EXTRACT_FACTS"]
        facts_response = await client.chat.completions.create(
            model="deepseek-reasoner",
            messages=[
                {"role": "system", "content": facts_prompt},
                {"role": "user", "content": f"JSON ДАННЫЕ:\n{json.dumps(context, indent=2, ensure_ascii=False)}\n\nВОПРОС:\n{query}"}
            ],
            temperature=0.1, timeout=60.0
        )
        extracted_facts = facts_response.choices[0].message.content

        # Шаг 2: Синтез анализа на основе фактов
        analysis_prompt = prompts.ANALYTICS_PROMPTS["SYNTHESIZE_ANALYSIS"]
        analysis_response = await client.chat.completions.create(
            model="deepseek-reasoner",
            messages=[
                {"role": "system", "content": analysis_prompt},
                {"role": "user", "content": f"ИСХОДНЫЙ ВОПРОС:\n{query}\n\nКЛЮЧЕВЫЕ ФАКТЫ:\n{extracted_facts}"}
            ],
            temperature=0.7, timeout=90.0
        )
        analysis_text = analysis_response.choices[0].message.content

        # Шаг 3: Оценка рисков (всегда добавляется)
        risk_prompt = prompts.ANALYTICS_PROMPTS["RISK_ASSESS"]
        risk_response = await client.chat.completions.create(
            model="deepseek-reasoner",
            messages=[
                {"role": "system", "content": risk_prompt},
                {"role": "user", "content": f"JSON ДАННЫЕ:\n{json.dumps(context, indent=2, ensure_ascii=False)}"}
            ],
            temperature=0.3, timeout=60.0
        )
        risk_text = risk_response.choices[0].message.content

        # Собираем финальный ответ
        final_answer = f"{analysis_text}\n\n---\n\n{risk_text}"
        return final_answer

    except Exception as e:
        return f"Произошла ошибка при обращении к AI-аналитику: {e}"
