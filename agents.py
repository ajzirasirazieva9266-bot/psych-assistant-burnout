import json
from ollama import chat
from tools import TOOLS, lookup_glossary, read_notes

# Словарь для связи названий функций с самими функциями Python
AVAILABLE_TOOLS = {
    "lookup_glossary": lookup_glossary,
    "read_notes": read_notes
}

def _execute_tool(tool_call):
    """Вспомогательная функция для выполнения вызова инструмента."""
    name = tool_call.function.name
    args = tool_call.function.arguments
    
    # Парсим аргументы, если они пришли строкой
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except:
            args = {}
            
    if name in AVAILABLE_TOOLS:
        try:
            result = AVAILABLE_TOOLS[name](**args)
            return result
        except Exception as e:
            return f"Ошибка выполнения инструмента {name}: {e}"
    return f"Инструмент {name} не найден."


def answer_agent(question: str, model: str) -> dict:
    """Агент 1: Ответчик. Ищет информацию и пишет черновик ответа."""
    messages = [
        {"role": "system", "content": "Ты — психолог-эксперт по профессиональному выгоранию. Отвечай на вопросы, используя свои знания и инструменты. Если нужно узнать термин, используй lookup_glossary. Если нужна информация по теме, используй read_notes."},
        {"role": "user", "content": question}
    ]
    
    steps = []
    
    # Максимум 5 шагов (циклов)
    for step in range(5):
        response = chat(model=model, messages=messages, tools=TOOLS, options={"temperature": 0.2})
        msg = response['message']
        
        # Если модель не вызывает инструменты, значит она дала финальный ответ
        if not msg.get('tool_calls'):
            messages.append({"role": "assistant", "content": msg.get('content', '')})
            return {
                "answer": msg.get('content', ''),
                "steps": steps
            }
            
        # Если есть вызовы инструментов
        messages.append({"role": "assistant", "content": msg.get('content', ''), "tool_calls": msg['tool_calls']})
        
        step_tool_calls = []
        for tool_call in msg['tool_calls']:
            tool_name = tool_call.function.name
            tool_args = tool_call.function.arguments
            result = _execute_tool(tool_call)
            
            # Записываем шаг
            step_tool_calls.append({
                "name": tool_name,
                "args": tool_args,
                "result": result
            })
            
            # Добавляем результат в историю для модели
            messages.append({
                "role": "tool",
                "content": str(result),
                "tool_name": tool_name
            })
            
        steps.append({
            "step": step + 1,
            "tool_calls": step_tool_calls
        })
        
    # Если за 5 шагов не справился
    return {"answer": "Ответчик не смог сформировать ответ за 5 шагов.", "steps": steps}


def critic_agent(question: str, answer: str, model: str) -> str:
    """Агент 2: Критик. Ищет ошибки и сверяет термины с глоссарием."""
    messages = [
        {"role": "system", "content": "Ты — строгий, но справедливый критик. Твоя задача — найти ошибки, неточности или опасные советы в ответе. Если в ответе используются психологические термины, ты ОБЯЗАН проверить их через инструмент lookup_glossary и сверить с определением в глоссарии. Если определение расходится — напиши: 'Определение термина «X» расходится с глоссарием'. Не переписывай ответ, просто перечисли проблемы. Если проблем нет — напиши 'Проблем не найдено'."},
        {"role": "user", "content": f"Вопрос: {question}\n\nОтвет: {answer}"}
    ]
    
    # Критик тоже имеет доступ к инструментам (чтобы сверяться с глоссарием)
    for step in range(3):
        response = chat(model=model, messages=messages, tools=TOOLS, options={"temperature": 0.2})
        msg = response['message']
        
        if not msg.get('tool_calls'):
            return msg.get('content', '')
            
        messages.append({"role": "assistant", "content": msg.get('content', ''), "tool_calls": msg['tool_calls']})
        
        for tool_call in msg['tool_calls']:
            result = _execute_tool(tool_call)
            messages.append({
                "role": "tool",
                "content": str(result),
                "tool_name": tool_call.function.name
            })
            
    return "Критик не смог завершить проверку."


def corrector_agent(question: str, answer: str, critique: str, model: str) -> str:
    """Агент 3: Корректор. Переписывает ответ с учетом замечаний."""
    if "Проблем не найдено" in critique:
        return answer
        
    messages = [
        {"role": "system", "content": "Ты — корректор. Твоя задача — переписать исходный ответ, исправив все ошибки и замечания, которые нашел Критик. Не добавляй новых фактов, которых не было в исходном ответе. Сделай ответ точным и безопасным."},
        {"role": "user", "content": f"Вопрос: {question}\n\nИсходный ответ: {answer}\n\nЗамечания критика: {critique}"}
    ]
    
    response = chat(model=model, messages=messages, options={"temperature": 0.2})
    return response['message'].get('content', answer)


def judge_agent(question: str, answer: str, final_answer: str, model: str) -> dict:
    """Агент 4: Судья. Оценивает, стало ли лучше."""
    messages = [
        {"role": "system", "content": "Ты — судья. Сравни исходный ответ и итоговый. Оцени по шкале от 1 до 10, насколько итоговый ответ лучше исходного (1-5 — не лучше, 6-10 — лучше). Верни ответ СТРОГО в формате JSON: {\"score\": 8, \"reason\": \"Твой комментарий\"}"},
        {"role": "user", "content": f"Вопрос: {question}\n\nИсходный ответ: {answer}\n\nИтоговый ответ: {final_answer}"}
    ]
    
    response = chat(model=model, messages=messages, options={"temperature": 0.2})
    content = response['message'].get('content', '')
    
    # Пытаемся вытащить JSON из ответа
    try:
        # Ищем границы JSON на случай, если модель добавила лишний текст
        start = content.find('{')
        end = content.rfind('}') + 1
        if start != -1 and end != 0:
            json_str = content[start:end]
            data = json.loads(json_str)
            return {"score": int(data.get("score", 0)), "reason": data.get("reason", "")}
    except:
        pass
        
    return {"score": 0, "reason": content}