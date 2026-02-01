import openpyxl
import uuid
from datetime import datetime

# Фиксированные значения
FIXED_COMPANY_GUID = '96971446-dce6-487f-834b-8f8aad189c32'
FIXED_AUTHOR_GUID = '67d983e0-f1af-4a77-aa93-bf20caae346d'
FIXED_EDITOR_GUID = '67d983e0-f1af-4a77-aa93-bf20caae346d'
FIXED_IS_DELETED = False
FIXED_MOONKIGHTNING = False


# Функция для генерации случайного GUID
def generate_guid():
    return str(uuid.uuid4())


# Функция для загрузки данных из Excel
def load_data_from_excel(file_path):
    workbook = openpyxl.load_workbook(file_path)
    sheet = workbook.active
    data = []

    # Предполагается, что первая строка содержит заголовки
    for row in sheet.iter_rows(min_row=2, values_only=True):
        data.append(row)

    return data


# Функция для генерации SQL-скрипта
def generate_sql_script(data):
    now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql_statements = []

    # 1. Создание временной таблицы
    sql_statements.append(
        "CREATE TEMP TABLE temp_local_dictionary (crop_id INT, value TEXT, ext_id TEXT, local_key_id INT);")

    # 2. Вставка данных из Excel во временную таблицу
    for row in data:
        crop_id = row[0]
        value = row[1]
        ext_id = row[2]

        # Проверка наличия значений
        if not crop_id or not value:
            continue  # Пропустить строку, если crop_id или value отсутствуют

        # Вставка данных во временную таблицу
        sql_statements.append(
            f"INSERT INTO temp_local_dictionary (crop_id, value, ext_id) VALUES ({crop_id}, '{value}', '{ext_id}');")

    # 3. Формирование запросов для добавления данных в local_dictionary и получение local_key_id
    for row in data:
        value = row[1]

        if not value:
            continue  # Пропустить строку, если значение отсутствует

        # Формирование SQL-запроса для вставки в local_dictionary
        sql_statements.append(f"""
            WITH ins AS (
                INSERT INTO local_dictionary (key_id, language_iso, value)
                VALUES (nextval('local_dictionary_seq'), 'rus', '{value}')
                RETURNING key_id
            )
            UPDATE temp_local_dictionary
            SET local_key_id = (SELECT key_id FROM ins)
            WHERE value = '{value}';
            """)

    # 5. Формирование запроса для вставки в crop_products
    for row in data:
        crop_id = row[0]
        value = row[1]
        ext_id = row[2]

        if not crop_id or not value:
            continue  # Пропустить строку, если значение отсутствует

        # Получение local_key_id из временной таблицы
        sql_statements.append(f"""
        INSERT INTO crop_products (
            crop_id, name_local_key_id, guid, company_guid, is_deleted, author_guid, 
            editor_guid, created_at, updated_at, ext_id, parent_guid, 
            description_local_key_id, additional_info, variety_id, reproduction_id, last_reproduction_id, moonlighting, 
            thousand_mass, amount_seeds, year
        ) VALUES (
            {crop_id}, (SELECT local_key_id FROM temp_local_dictionary WHERE value = '{value}'), '{generate_guid()}', 
            '{FIXED_COMPANY_GUID}', {FIXED_IS_DELETED}, '{FIXED_AUTHOR_GUID}', 
            '{FIXED_EDITOR_GUID}', '{now}', '{now}', '{ext_id}', NULL, 
            NULL, NULL, NULL, NULL, NULL, {FIXED_MOONKIGHTNING}, 
            NULL, NULL, NULL
        );
        """)

    return "\n".join(sql_statements)


# Основная функция
def main():
    # Путь к файлу Excel
    excel_file = 'seed.xlsx'

    # Загрузка данных из Excel
    data = load_data_from_excel(excel_file)

    # Генерация SQL-скрипта
    sql_script = generate_sql_script(data)

    # Запись SQL-скрипта в текстовый файл
    with open('output.sql', 'w', encoding='utf-8') as file:
        file.write(sql_script)


if __name__ == '__main__':
    main()