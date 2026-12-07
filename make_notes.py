from ollama import chat
import os

# Создаем папку notes, если её нет
if not os.path.exists("data/notes"):
    os.makedirs("data/notes")

# Темы для заметок
topics = {
    "definition": "Что такое профессиональное выгорание? Дайте развернутое определение.",
    "symptoms": "Какие основные симптомы и стадии профессионального выгорания выделяют исследователи?",
    "causes": "Какие основные причины и факторы риска приводят к выгоранию?",
    "prevention": "Какие методы профилактики и преодоления выгорания существуют?"
}

print("Генерирую заметки...")

for filename, question in topics.items():
    print(f"Пишу заметку: {filename}...")
    
    prompt = f"""
    Ты — эксперт по психологии. Напиши краткую научную заметку (1-2 абзаца) на русском языке на тему: "{question}"
    Пиши академическим, но понятным языком. Без воды.
    """
    
    response = chat(
        model='qwen2.5:3b',
        messages=[{'role': 'user', 'content': prompt}]
    )
    
    # Сохраняем в файл
    filepath = f"data/notes/{filename}.txt"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(response['message']['content'])
        
print("Готово! Все заметки сохранены в data/notes/")