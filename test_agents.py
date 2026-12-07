from agents import answer_agent, critic_agent, corrector_agent, judge_agent

# Берем твою локальную модель
MODEL = "qwen2.5:3b"
question = "Что такое профессиональное выгорание и какие у него симптомы?"

print("1. Запускаю Ответчика...")
ans_data = answer_agent(question, MODEL)
print("Ответчик ответил:", ans_data['answer'][:100], "...\n")

print("2. Запускаю Критика...")
critique = critic_agent(question, ans_data['answer'], MODEL)
print("Критик сказал:", critique[:100], "...\n")

print("3. Запускаю Корректора...")
final = corrector_agent(question, ans_data['answer'], critique, MODEL)
print("Корректор выдал:", final[:100], "...\n")

print("4. Запускаю Судью...")
judge_res = judge_agent(question, ans_data['answer'], final, MODEL)
print("Судья поставил оценку:", judge_res['score'], "из 10. Причина:", judge_res['reason'])