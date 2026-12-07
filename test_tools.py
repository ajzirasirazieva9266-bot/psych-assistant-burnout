from tools import lookup_glossary, read_notes

def test_lookup_existing():
    res = lookup_glossary("профессиональное выгорание")
    assert "не найден" not in res, "Существующий термин не найден"

def test_lookup_not_existing():
    res = lookup_glossary("несуществующий_термин_123")
    assert "не найден" in res, "Должна быть ошибка о том, что термин не найден"

def test_lookup_empty():
    res = lookup_glossary("")
    assert "не найден" in res, "Пустой термин должен возвращать ошибку"

def test_read_notes_existing():
    res = read_notes("definition")
    assert "не найдено" not in res, "Заметка definition не найдена"

def test_read_notes_not_existing():
    res = read_notes("bad_topic")
    assert "не найдено" in res, "Должна быть ошибка о том, что заметка не найдена"

if __name__ == "__main__":
    test_lookup_existing()
    test_lookup_not_existing()
    test_lookup_empty()
    test_read_notes_existing()
    test_read_notes_not_existing()
    print("Все 5 тестов пройдены успешно!")