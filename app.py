import streamlit as st
import json
import os
import pandas as pd
from multi_agent_core import run_pipeline

# Настройка страницы
st.set_page_config(page_title="Психолог-ассистент", page_icon="🧠", layout="wide")

# Загрузка глоссария (с кешированием)
@st.cache_data
def load_glossary():
    filepath = "data/glossary.json"
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

glossary = load_glossary()

# --- САЙДБАР ---
with st.sidebar:
    st.header("⚙️ Настройки")
    
    # Выбор модели (заглушка, так как у нас локально qwen2.5:3b)
    model = st.selectbox("Выберите модель", ["qwen2.5:3b", "qwen2.5:7b"])
    
    show_steps = st.checkbox("Показывать шаги Ответчика", value=True)
    use_judge = st.checkbox("Вызывать судью", value=True)
    
    if st.button("Очистить историю"):
        st.session_state.messages = []
        st.rerun()

# --- ОСНОВНАЯ ОБЛАСТЬ ---
st.title("🧠 Мультиагентный ассистент психолога")
st.subheader("Тема: Профессиональное выгорание")
st.caption("⚠️ Ассистент не заменяет консультацию специалиста. Ответы носят информационный характер.")

# Проверка наличия данных
if glossary is None:
    st.warning("⚠️ glossary.json не найден в папке data/")
if not os.path.exists("data/notes"):
    st.warning("⚠️ Папка data/notes/ не найдена")

# Инициализация истории чата
if "messages" not in st.session_state:
    st.session_state.messages = []

# Создаем вкладки
tab1, tab2 = st.tabs(["💬 Чат", "📊 Оценка"])

# --- ВКЛАДКА 1: ЧАТ ---
with tab1:
    # Отображение истории
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Поле ввода
    if prompt := st.chat_input("Ваш вопрос:"):
        # Добавляем вопрос пользователя в историю
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Запускаем агентов
        with st.chat_message("assistant"):
            with st.spinner("Агенты думают..."):
                try:
                    result = run_pipeline(prompt, model)
                    
                    # Выводим три колонки
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown("### 1. Ответчик")
                        st.write(result["answer"])
                        
                        if show_steps and result["answer_steps"]:
                            with st.expander("🔧 Шаги"):
                                for step in result["answer_steps"]:
                                    for call in step["tool_calls"]:
                                        st.write(f"**{call['name']}**({call['args']})")
                                        st.code(call['result'])
                                        
                    with col2:
                        st.markdown("### 2. Критик")
                        st.write(result["critique"])
                        
                    with col3:
                        st.markdown("### 3. Корректор")
                        st.write(result["final"])
                        
                        if result["changed"]:
                            st.success("Корректор улучшил ответ")
                        else:
                            st.info("Критик не нашёл проблем")
                            
                    # Вывод судьи
                    if use_judge:
                        st.metric("Оценка судьи", f"{result['judge']['score']}/10")
                        st.caption(result['judge']['reason'])
                        
                    # Сохраняем итоговый ответ в историю
                    st.session_state.messages.append({"role": "assistant", "content": result["final"]})
                    
                except Exception as e:
                    st.error(f"Ошибка: {e}")

# --- ВКЛАДКА 2: ОЦЕНКА ---
with tab2:
    st.header("📊 Автоматическая оценка")
    
    # Проверка на HF (демо-режим)
    if not os.path.exists("test_questions.json"):
        st.info("Для запуска оценки создайте файл test_questions.json")
    else:
        with open("test_questions.json", "r", encoding="utf-8") as f:
            test_questions = json.load(f)
            
        if st.button("Прогнать все тесты"):
            results = []
            progress_bar = st.progress(0)
            
            for i, item in enumerate(test_questions):
                q = item["question"]
                res = run_pipeline(q, model)
                
                found = any(kw.lower() in res["final"].lower() for kw in item["expected_keywords"])
                
                results.append({
                    "Вопрос": q,
                    "Найден": "Да" if found else "Нет",
                    "Критик нашёл": "Да" if "Проблем не найдено" not in res["critique"] else "Нет",
                    "Корректор изменил": "Да" if res["changed"] else "Нет",
                    "Оценка": res["judge"]["score"]
                })
                progress_bar.progress((i + 1) / len(test_questions))
                
            df = pd.DataFrame(results)
            st.dataframe(df)
            
            avg_score = df["Оценка"].mean()
            critic_pct = (df["Критик нашёл"] == "Да").mean() * 100
            
            st.metric("Средняя оценка", f"{avg_score:.1f}/10")
            st.metric("Доля случаев, где Критик нашёл проблемы", f"{critic_pct:.0f}%")