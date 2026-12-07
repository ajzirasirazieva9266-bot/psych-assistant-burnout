from ollama import chat

response = chat(
    model='qwen2.5:3b',
    messages=[
        {'role': 'user', 'content': 'Что такое эмоциональное выгорание? Ответь в двух предложениях по-русски.'}
    ]
)
print(response['message']['content'])