# app/services/ai_service.py
import json
import re
import httpx
from datetime import datetime
from openai import AsyncOpenAI, APITimeoutError, APIConnectionError
from app.core import config

client = AsyncOpenAI(api_key=config.DEEPSEEK_API_KEY_CHAT, base_url=config.API_URL) if config.DEEPSEEK_API_KEY_CHAT else None

async def get_structured_task(task_text: str, participants_context: str) -> dict:
    if not client:
        return {"error": "Клиент AI не был инициализирован."}

    final_prompt = config.TASK_EXTRACTION_PROMPT_TEMPLATE.format(
        current_date=datetime.now().strftime('%d.%m.%Y'),
        participants_context=participants_context,
        task_text=task_text
    )

    try:
        response = await client.chat.completions.create(
            model="deepseek-chat",  # <--- ВОЗВРАЩАЕМ БЫСТРУЮ И ПРОВЕРЕННУЮ МОДЕЛЬ
            messages=[{"role": "user", "content": final_prompt}],
            temperature=0.1,
            timeout=25.0  # <--- Возвращаем адекватный таймаут
        )
        
        raw_response_content = response.choices[0].message.content
        json_match = re.search(r'\{.*\}', raw_response_content, re.DOTALL)
        if not json_match:
            return {"error": "AI вернул ответ без JSON.", "raw_response": raw_response_content}
        
        return json.loads(json_match.group(0))

    except APITimeoutError:
        return {"error": "Запрос к AI занял слишком много времени (больше 25с)."}
    except Exception as e:
        if isinstance(e, httpx.HTTPStatusError):
             return {"error": f"Ошибка HTTP {e.response.status_code}. Проверьте URL и модель."}
        return {"error": f"Неожиданная ошибка в AI-сервисе: {type(e).__name__}"}
