import os
import pandas as pd
from datetime import datetime

def generate_sql_script(input_file_path, output_file_path):
    # Читаем Excel файл
    df = pd.read_excel(input_file_path, header=0)
    
    # Проверяем наличие необходимых столбцов
    required_columns = ['crop_id', 'field_name', 'company_guid', 'date']
    if not all(col in df.columns for col in required_columns):
        raise ValueError("В файле отсутствуют необходимые столбцы: " + str([col for col in required_columns if col not in df.columns]))
    
    # Выводим первые несколько значений столбца date для отладки
    print("Первые 5 значений столбца 'date':")
    print(df['date'].head())
    
    # Открываем файл для записи SQL
    with open(output_file_path, 'w', encoding='utf-8') as output_file:
        # Начало транзакции
        output_file.write("BEGIN TRANSACTION;\n\n")
        
        # Шаблон для UPDATE-запроса с проверкой существования записи
        update_template = """
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 
        FROM field_seedings fs
        JOIN fields f ON fs.field_guid = f.guid
        WHERE f.name = '{field_name}'
        AND f.company_guid = '{company_guid}'
        AND fs.season_id = '34'
    ) THEN
        UPDATE field_seedings fs
        SET
            crop_id = {crop_id},
            fact_sowing_datetime = '{fact_sowing_datetime}',
            updated_at = NOW()
        FROM fields f
        WHERE fs.field_guid = f.guid
        AND f.name = '{field_name}'
        AND f.company_guid = '{company_guid}'
        AND fs.season_id = '34';
    END IF;
END $$;
"""
        
        # Обрабатываем каждую строку DataFrame
        for index, row in df.iterrows():
            # Обрабатываем пустые значения
            crop_id = str(row['crop_id']) if pd.notna(row['crop_id']) else 'NULL'
            
            # Экранируем одинарные кавычки в field_name
            field_name = str(row['field_name']).replace("'", "''")
            company_guid = str(row['company_guid'])  # Убеждаемся, что company_guid — строка
            
            # Обрабатываем fact_sowing_datetime из столбца 'date'
            date_value = row['date']
            if pd.notna(date_value):
                try:
                    # Если значение уже является datetime объектом, просто форматируем его
                    if isinstance(date_value, (pd.Timestamp, datetime)):
                        fact_sowing_datetime = date_value.strftime('%Y-%m-%d %H:%M:%S.000')
                    else:
                        # Если это строка, пробуем парсить
                        date_obj = datetime.strptime(str(date_value), '%d.%m.%Y')
                        fact_sowing_datetime = date_obj.strftime('%Y-%m-%d %H:%M:%S.000')
                except (ValueError, TypeError) as e:
                    print(f"Ошибка обработки даты в строке {index}: {date_value}, ошибка: {e}")
                    fact_sowing_datetime = '2025-04-01 00:00:00.000'  # Кастомное значение при неверном формате
            else:
                fact_sowing_datetime = '2025-04-01 00:00:00.000'  # Кастомное значение при отсутствии даты
            
            # Формируем SQL-запрос
            sql = update_template.format(
                field_name=field_name,
                company_guid=company_guid,
                crop_id=crop_id,
                fact_sowing_datetime=fact_sowing_datetime
            )
            
            output_file.write(sql)
        
        # Завершение транзакции
        output_file.write("\nCOMMIT TRANSACTION;\n")

def main():
    # Используем текущую рабочую директорию
    current_dir = os.getcwd()
    
    # Предполагаем, что входной файл называется 'data.xlsx'
    input_file_path = os.path.join(current_dir, 'data.xlsx')
    output_file_path = os.path.join(current_dir, 'insert_script.sql')
    
    # Проверяем существование входного файла
    if not os.path.exists(input_file_path):
        print(f"Ошибка: Файл {input_file_path} не найден")
        return
    
    try:
        generate_sql_script(input_file_path, output_file_path)
        print(f"SQL-скрипт успешно сгенерирован: {output_file_path}")
    except Exception as e:
        print(f"Произошла ошибка: {str(e)}")

if __name__ == "__main__":
    main()