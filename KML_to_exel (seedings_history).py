import os
import xml.etree.ElementTree as ET
from openpyxl import load_workbook
from datetime import datetime


# Функция для извлечения названий и дополнительной информации из KML
def extract_data_from_kml(file_path):
    data = []
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Определение пространства имен KML.  Важно для правильного поиска элементов.
    namespaces = {'kml': 'http://www.opengis.net/kml/2.2'}

    # Исправляем поиск Placemark.  Используем пространство имен при поиске.  И поиск должен быть абсолютным, от корня.
    for placemark in root.findall('.//kml:Placemark', namespaces):  # Исправлено: использование пространства имен
        name = placemark.find('kml:name', namespaces)

        if name is not None:
            name_text = name.text
        else:
            name_text = None

        extended_data = placemark.find('kml:ExtendedData', namespaces)
        if extended_data is not None:
            # Извлекаем данные из ExtendedData. Обязательно используем пространство имен.
            previous_crop_name = extended_data.find('.//kml:Data[@name="previous_crop_name"]/kml:value', namespaces)
            current_year_sowing_date = extended_data.find('.//kml:Data[@name="current_year_sowing_date"]/kml:value', namespaces)
            tillable_area = extended_data.find('.//kml:Data[@name="tillable_area"]/kml:value', namespaces)
            current_crop_name = extended_data.find('.//kml:Data[@name="current_crop_name"]/kml:value', namespaces)
            current_year_harvesting_date = extended_data.find('.//kml:Data[@name="current_year_harvesting_date"]/kml:value', namespaces)

            previous_crop_name_text = previous_crop_name.text if previous_crop_name is not None else None
            current_year_sowing_date_text = format_date(current_year_sowing_date.text) if current_year_sowing_date is not None else None
            tillable_area_text = tillable_area.text if tillable_area is not None else None
            current_crop_name_text = current_crop_name.text if current_crop_name is not None else None
            current_year_harvesting_date_text = format_date(current_year_harvesting_date.text) if current_year_harvesting_date is not None else None

        else:
            previous_crop_name_text = None
            current_year_sowing_date_text = None
            tillable_area_text = None
            current_crop_name_text = None
            current_year_harvesting_date_text = None

        data.append((name_text, tillable_area_text, previous_crop_name_text, current_crop_name_text,
                         current_year_sowing_date_text, current_year_harvesting_date_text))

    return data


# Функция для форматирования даты
def format_date(date_str):
    if date_str is None:
        return None
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        return date_obj.strftime("%d.%m.%Y")
    except ValueError:
        return date_str


# Функция для добавления данных в Excel файл
def add_data_to_excel(data, excel_file_path):
    # Загрузка существующего Excel файла или создание нового
    try:
        workbook = load_workbook(excel_file_path)
    except FileNotFoundError:
        print("Файл Excel не найден.")
        return

    sheet = workbook.active

    # Начальная строка для записи
    start_row = 2
    if sheet.max_row > 1:
        start_row = sheet.max_row + 1

    for entry in data:
        name, tillable_area, previous_crop_name, current_crop_name, current_year_sowing_date, current_year_harvesting_date = entry
        sheet.cell(row=start_row, column=1, value=name)
        sheet.cell(row=start_row, column=2, value=tillable_area)
        sheet.cell(row=start_row, column=3, value=previous_crop_name)
        sheet.cell(row=start_row, column=4, value=current_crop_name)
        sheet.cell(row=start_row, column=5, value=current_year_sowing_date)
        sheet.cell(row=start_row, column=6, value=current_year_harvesting_date)
        start_row += 1

    workbook.save(excel_file_path)
    print(f"Данные сохранены в {excel_file_path}")

# Папка с файлом скрипта
dir_path = os.path.dirname(os.path.realpath(__file__))

# Список для хранения всех данных
all_data = []

# Перебор файлов в папке в поисках KML
for file in os.listdir(dir_path):
    if file.endswith(".kml"):
        file_path = os.path.join(dir_path, file)
        data = extract_data_from_kml(file_path)
        all_data.extend(data)

# Добавление всех найденных данных в Excel
excel_file_path = os.path.join(dir_path, "Добавление полей.xlsx")  # Название вашего .xlsx файла
add_data_to_excel(all_data, excel_file_path)

print("Данные из Placemark были успешно добавлены в Excel.")
print(f"Общее количество добавленных Placemark: {len(all_data)}")