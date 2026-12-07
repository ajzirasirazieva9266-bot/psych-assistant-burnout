from pypdf import PdfReader, PdfWriter
import os

# Имя исходного файла и папки для сохранения
input_file = "full_book.pdf.pdf"
output_dir = "data"
output_file = os.path.join(output_dir, "source.pdf")

# Создаем папку data, если её нет
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

try:
    # Открываем книгу
    reader = PdfReader(input_file)
    writer = PdfWriter()
    
    # Берем первые 30 страниц (или меньше, если книга короче)
    # ВАЖНО: если первые страницы — это обложка и пустые листы, мы можем взять страницы с 5 по 35
    # Давай возьмем с 5 по 35 (индексы 4:34), так как в начале обычно титульники
    start_page = 4
    end_page = min(34, len(reader.pages))
    
    for i in range(start_page, end_page):
        writer.add_page(reader.pages[i])
        
    # Сохраняем результат
    with open(output_file, "wb") as f:
        writer.write(f)
        
    print(f"Готово! Взято страниц: {end_page - start_page}. Файл сохранен как {output_file}")
    
except Exception as e:
    print(f"Ошибка: {e}")