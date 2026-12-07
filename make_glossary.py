from pypdf import PdfReader
from ollama import chat
import json
import os

# 1. Читаем текст из нашего PDF (30 страниц)
print("Читаю PDF...")
reader = PdfReader("data/source.pdf")
text = ""
for page in reader.pages:
    text += page.extract_text() + "\n"

# Берем первые 15000 символов (чтобы не перегружать модель)
text = text[:15000]

# 2. Просим модель сделать глоссарий
print("Отправляю текст модели (это может занять 1-2 минуты)...")
prompt = f"""
Ты — ассистент-психолог. Вот текст из научной книги на английском языке.
Твоя задача: найти в тексте 10 ключевых терминов по теме "Профессиональное выгорание" и дать им определения НА РУССКОМ ЯЗЫКЕ (1-2 предложения).
Верни результат СТРОГО в формате JSON, где ключ — это термин на русском, а значение — определение на русском.
Никакого лишнего текста, только JSON.

Текст:
{text}
"""

response = chat(
    model='qwen2.5:3b',
    messages=[{'role': 'user', 'content': prompt}]
)

# 3. Сохраняем результат
result_text = response['message']['content']

# Очищаем от возможных markdown-тегов (```json ... ```)
if "```json" in result_text:
    result_text = result_text.split("```json")[1].split("```")[0]
elif "```" in result_text:
    result_text = result_text.split("```")[1].split("```")[0]

try:
    glossary = json.loads(result_text.strip())
    # Сохраняем в файл
    with open("data/glossary.json", "w", encoding="utf-8") as f:
        json.dump(glossary, f, ensure_ascii=False, indent=2)
    print("Готово! Глоссарий сохранен в data/glossary.json")
except Exception as e:
    print(f"Ошибка при создании JSON: {e}")
    print("Вот что ответила модель:", result_text)