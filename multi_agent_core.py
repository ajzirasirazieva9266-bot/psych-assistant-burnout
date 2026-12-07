from agents import answer_agent, critic_agent, corrector_agent, judge_agent

def run_pipeline(question: str, model: str) -> dict:
    """
    Запускает всю цепочку: Ответчик -> Критик -> Корректор -> Судья.
    Возвращает словарь со всеми результатами.
    """
    # 1. Ответчик
    answer_data = answer_agent(question, model)
    answer = answer_data["answer"]
    steps = answer_data["steps"]

    # Если Ответчик не справился, прерываем цепочку
    if answer.startswith("Ответчик не смог"):
        return {
            "question": question,
            "answer": answer,
            "answer_steps": steps,
            "critique": "Цепочка прервана.",
            "final": answer,
            "judge": {"score": 0, "reason": "Ответчик не справился."},
            "changed": False
        }

    # 2. Критик
    critique = critic_agent(question, answer, model)

    # 3. Корректор
    final = corrector_agent(question, answer, critique, model)

    # 4. Судья
    judge_result = judge_agent(question, answer, final, model)

    # Проверяем, изменился ли ответ
    changed = (final.strip() != answer.strip())

    return {
        "question": question,
        "answer": answer,
        "answer_steps": steps,
        "critique": critique,
        "final": final,
        "judge": judge_result,
        "changed": changed
    }