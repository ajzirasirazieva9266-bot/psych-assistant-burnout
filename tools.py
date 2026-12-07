import json
import os

# Функция для поиска термина в глоссарии
def lookup_glossary(term: str) -> str:
    """Ищет определение психологического термина в глоссарии."""
    if not term:
        return "Термин не найден в глоссарии."
        
    filepath = "data/glossary.json"
    if not os.path.exists(filepath):
        return "Ошибка: файл glossary.json не найден."
        
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            glossary = json.load(f)
            
        # Приводим искомый термин к нижнему регистру и меняем пробелы на _
        term_clean = term.lower().replace(" ", "_")
        
        for key, value in glossary.items():
            key_clean = key.lower().replace(" ", "_")
            if key_clean == term_clean:
                return value
                
        return f"Термин «{term}» не найден в глоссарии."
    except Exception as e:
        return f"Ошибка при чтении глоссария: {e}"

# Функция для чтения заметок
def read_notes(topic: str) -> str:
    """Читает текст заметки по определенной теме."""
    if not topic:
        return "Заметок по теме не найдено."
        
    filepath = f"data/notes/{topic}.txt"
    if not os.path.exists(filepath):
        return f"Заметок по теме «{topic}» не найдено."
        
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Ошибка при чтении заметки: {e}"

# Описание инструментов для нейросети (Tool Calling)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_glossary",
            "description": "Ищет определение психологического термина в глоссарии. Принимает термин на русском языке.",
            "parameters": {
                "type": "object",
                "required": ["term"],
                "properties": {
                    "term": {"type": "string", "description": "Термин, например «Профессиональное выгорание» или «Компенсация»"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_notes",
            "description": "Читает текст заметки по определенной теме. Доступные темы: definition, symptoms, causes, prevention.",
            "parameters": {
                "type": "object",
                "required": ["topic"],
                "properties": {
                    "topic": {"type": "string", "description": "Тема заметки: definition, symptoms, causes, prevention."}
                }
            }
        }
    }
]