import pandas as pd
import sys

# Параметры
input_file = "tools.xlsx"
output_sql_file = "insert_script.sql"

try:
    # Попытка чтения как Excel-файл
    try:
        df = pd.read_excel(input_file, dtype={'ext_id': str, 'state_number': str, 'description': str, 
                                             'serial_number': str, 'inventory_number': str})
        print("Файл успешно прочитан как Excel.")
    except Exception as e:
        print(f"Не удалось прочитать как Excel: {e}")
        # Попытка чтения как CSV с табуляцией
        try:
            df = pd.read_csv(input_file, sep='\t', encoding='utf-8', 
                             dtype={'ext_id': str, 'state_number': str, 'description': str, 
                                    'serial_number': str, 'inventory_number': str}, 
                             on_bad_lines='warn')
            print("Файл прочитан как CSV с табуляцией.")
        except Exception as csv_e:
            print(f"Ошибка чтения как CSV: {csv_e}")
            sys.exit(1)

    # Проверка данных
    print(f"Всего строк в файле: {len(df)}")
    print(f"Столбцы в данных: {list(df.columns)}")

    # Проверка наличия необходимых столбцов
    required_columns = ['guid', 'ext_id', 'state_number', 'description', 'company_guid', 
                        'tool_type_id', 'serial_number', 'tool_model_guid', 'structure_guid', 
                        'inventory_number', 'tool_width', 'author_guid', 'editor_guid', 
                        'is_deleted', 'created_at', 'updated_at']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        print(f"Ошибка: отсутствуют необходимые столбцы: {missing_columns}")
        sys.exit(1)

    # Очистка данных: замена пустых строк и '#NA' на NA
    for col in ['ext_id', 'state_number', 'description', 'serial_number', 'inventory_number']:
        df[col] = df[col].replace(['', '#NA'], pd.NA)

    # Проверка дубликатов guid
    duplicates = df[df.duplicated(subset=['guid'], keep=False)]
    if not duplicates.empty:
        print(f"Найдено {len(duplicates)} записей с дублирующимися guid:")
        print(duplicates[['guid', 'ext_id']])
        # Удаляем дубликаты, оставляем первую запись
        df = df.drop_duplicates(subset=['guid'], keep='first')
        print(f"После удаления дубликатов осталось строк: {len(df)}")

    # Генерация SQL-запросов
    sql_queries = []
    for _, row in df.iterrows():
        # Подготовка значений для SQL
        values = []
        for col in required_columns:
            value = row[col]
            if pd.isna(value) or (isinstance(value, str) and value.strip() == ''):
                values.append('NULL')
            elif col in ['guid', 'ext_id', 'state_number', 'description', 'company_guid', 
                        'serial_number', 'tool_model_guid', 'structure_guid', 
                        'inventory_number', 'author_guid', 'editor_guid']:
                # Экранирование строковых значений
                escaped_value = str(value).replace("'", "''")
                values.append(f"'{escaped_value}'")
            elif col in ['created_at', 'updated_at']:
                # Обработка временных меток
                if str(value).strip().lower() == 'now':
                    values.append('CURRENT_TIMESTAMP')
                else:
                    values.append(f"'{value}'")
            elif col == 'is_deleted':
                # Булево значение
                values.append('TRUE' if value in [True, 'true', 'TRUE'] else 'FALSE')
            else:
                # Числовые значения (tool_type_id, tool_width)
                values.append(str(value))

        # Формирование SQL-запроса
        sql = f"""INSERT INTO tools ({', '.join(required_columns)})
VALUES ({', '.join(values)});"""
        sql_queries.append(sql)

    # Сохранение запросов в файл
    with open(output_sql_file, 'w', encoding='utf-8') as f:
        for query in sql_queries:
            f.write(query + '\n')

    print(f"Сгенерировано {len(sql_queries)} SQL-запросов.")
    print(f"Запросы сохранены в файл: {output_sql_file}")

except Exception as e:
    print(f"Произошла ошибка: {e}")
    sys.exit(1)