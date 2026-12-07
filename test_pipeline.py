from multi_agent_core import run_pipeline

MODEL = "qwen2.5:3b"
question = "Что такое компенсация при выгорании?"

print("Запускаю полный пайплайн...")
result = run_pipeline(question, MODEL)

print("\n--- РЕЗУЛЬТАТ ---")
print("Вопрос:", result['question'])
print("Исходный ответ:", result['answer'][:150], "...")
print("Критика:", result['critique'][:150], "...")
print("Итоговый ответ:", result['final'][:150], "...")
print("Оценка судьи:", result['judge']['score'], "из 10")
print("Ответ изменился?:", result['changed'])