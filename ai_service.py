"""
Сервис для работы с ИИ.
В учебном режиме использует правила (заглушку).
Для реального ИИ — раскомментируйте блок ниже и поставьте USE_REAL_AI = True.
"""
import random
from typing import Optional

# 🎓 Настройка режима
USE_REAL_AI = False  # Поставьте True, если подключаете реальный API


# =============================================================================
# 🧪 УЧЕБНЫЙ РЕЖИМ (заглушка) — работает всегда
# =============================================================================

def _mock_classify(description: str) -> str:
    """Классификация по ключевым словам"""
    text = description.lower()
    rules = {
        'работа': ['работа', 'проект', 'код', 'отчет', 'клиент', 'задача', 'срок'],
        'личное': ['мама', 'папа', 'друг', 'позвонить', 'семья', 'купить', 'встреча'],
        'здоровье': ['спорт', 'тренировка', 'сон', 'еда', 'бег', 'врач', 'прогулка'],
        'обучение': ['учеба', 'урок', 'тест', 'книга', 'колледж', 'пара', 'дз']
    }
    for category, keywords in rules.items():
        if any(word in text for word in keywords):
            return category
    return "другое"


def _mock_estimate_time(description: str) -> int:
    """Оценка времени: чем длиннее описание — тем больше времени"""
    words = len(description.split())
    base = max(10, min(words * 5, 180))
    return random.randint(base - 15, base + 15)


def _mock_breakdown(description: str) -> list[str]:
    """Разбиение сложной задачи на подзадачи"""
    if len(description) < 10:
        return []
    return [
        f"📋 Подготовить: {description[:40]}...",
        "✍️ Выполнить основную часть",
        "✅ Проверить результат и завершить"
    ]


# =============================================================================
# 🌐 РЕЖИМ С РЕАЛЬНЫМ ИИ (раскомментируйте при наличии API)
# =============================================================================
# if USE_REAL_AI:
#     import httpx
#     import os
#     
#     OPENAI_KEY = os.getenv("OPENAI_API_KEY", "")
#     OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
#     
#     async def _real_classify(description: str) -> str:
#         prompt = f"Категория (работа/личное/здоровье/обучение/другое): '{description}'. Ответь одним словом."
#         if OPENAI_KEY:
#             async with httpx.AsyncClient() as client:
#                 resp = await client.post(
#                     "https://api.openai.com/v1/chat/completions",
#                     headers={"Authorization": f"Bearer {OPENAI_KEY}"},
#                     json={"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": prompt}], "max_tokens": 10}
#                 )
#                 return resp.json()["choices"][0]["message"]["content"].strip().lower()
#         async with httpx.AsyncClient() as client:
#             resp = await client.post(OLLAMA_URL, json={"model": "llama3.2", "prompt": prompt, "stream": False})
#             return resp.json()["response"].strip().lower()
#     
#     async def _real_estimate_time(description: str) -> int:
#         prompt = f"Сколько минут займёт: '{description}'. Верни только число."
#         # ... аналогично запрос к API ...
#         return 30  # заглушка
#     
#     async def _real_breakdown(description: str) -> list[str]:
#         prompt = f"Разбей задачу на 3 подзадачи: '{description}'. Верни список строк."
#         # ... запрос к API ...
#         return _mock_breakdown(description)  # фолбэк


# =============================================================================
# 🎯 ПУБЛИЧНЫЙ ИНТЕРФЕЙС — не меняйте, просто используйте в main.py
# =============================================================================

async def classify_task(description: str) -> str:
    """Определяет категорию задачи"""
    if USE_REAL_AI:
        # return await _real_classify(description)  # раскомментируйте при настройке
        pass  # заглушка, чтобы не было ошибки
    return _mock_classify(description)


async def estimate_time(description: str) -> int:
    """Оценивает время выполнения"""
    if USE_REAL_AI:
        # return await _real_estimate_time(description)
        pass
    return _mock_estimate_time(description)


async def breakdown_task(description: str, complexity: str) -> Optional[list[str]]:
    """Возвращает подзадачи, если сложность высокая"""
    if complexity != "high":
        return None
    if USE_REAL_AI:
        # return await _real_breakdown(description)
        pass
    return _mock_breakdown(description)