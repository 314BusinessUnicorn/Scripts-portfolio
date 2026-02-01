import openpyxl
import uuid
from datetime import datetime

# Фиксированные значения
FIXED_COMPANY_GUID = '96971446-dce6-487f-834b-8f8aad189c32'
FIXED_AUTHOR_GUID = '67d983e0-f1af-4a77-aa93-bf20caae346d'
FIXED_EDITOR_GUID = '67d983e0-f1af-4a77-aa93-bf20caae346d'
FIXED_IS_DELETED = False
FIXED_MOONLIGHTING = False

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

    for row in data:
        crop_id = row[0]
        name_local_key_id = row[1]

        # Проверка наличия значений crop_id и name_local_key_id
        if not crop_id or not name_local_key_id:
            continue  # Пропустить строку, если значения отсутствуют

        ext_id = row[2]
        parent_guid = f"'{row[3]}'" if row[3] else 'NULL'
        description_local_key_id = f"'{row[4]}'" if row[4] else 'NULL'
        variety_id = f"'{row[5]}'" if row[5] else 'NULL'
        reproduction_id = f"'{row[6]}'" if row[6] else 'NULL'
        thousand_mass = row[7] if row[7] else 'NULL'
        amount_seeds = row[8] if row[8] else 'NULL'
        year = row[9] if row[9] else 'NULL'

        # Генерация GUID для новой строки
        guid = generate_guid()

        # Формирование SQL-запроса
        sql = f"""
        INSERT INTO crop_products (
            crop_id, name_local_key_id, guid, company_guid, is_deleted, author_guid, 
            editor_guid, created_at, updated_at, ext_id, parent_guid, 
            description_local_key_id, variety_id, reproduction_id, moonlighting, 
            thousand_mass, amount_seeds, year
        ) VALUES (
            '{crop_id}', '{name_local_key_id}', '{guid}', '{FIXED_COMPANY_GUID}', {FIXED_IS_DELETED}, '{FIXED_AUTHOR_GUID}', 
            '{FIXED_EDITOR_GUID}', '{now}', '{now}', '{ext_id}', {parent_guid}, 
            {description_local_key_id}, {variety_id}, {reproduction_id}, {FIXED_MOONLIGHTING}, 
            {thousand_mass}, {amount_seeds}, {year}
        );
        """
        sql_statements.append(sql.strip())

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