import pandas as pd
import sys

# Параметры
input_file = "terminal_sensors.xlsx"
output_sql_file = "insert_script.sql"

try:
    # Попытка чтения как Excel-файл
    try:
        df = pd.read_excel(input_file, dtype={'name': str, 'title': str, 'sensor_parameters': str})
        print("Файл успешно прочитан как Excel.")
    except Exception as e:
        print(f"Не удалось прочитать как Excel: {e}")
        # Попытка чтения как CSV с табуляцией
        try:
            df = pd.read_csv(input_file, sep='\t', encoding='utf-8', 
                             dtype={'name': str, 'title': str, 'sensor_parameters': str}, 
                             on_bad_lines='warn')
            print("Файл прочитан как CSV с табуляцией.")
        except Exception as csv_e:
            print(f"Ошибка чтения как CSV: {csv_e}")
            sys.exit(1)

    # Проверка данных
    print(f"Всего строк в файле: {len(df)}")
    print(f"Столбцы в данных: {list(df.columns)}")

    # Проверка наличия необходимых столбцов
    required_columns = ['guid', 'terminal_binging_guid', 'sensor_type_id', 'unit_id', 
                        'name', 'title', 'sensor_parameters', 'is_deleted', 
                        'author_guid', 'editor_guid', 'created_at', 'updated_at']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        print(f"Ошибка: отсутствуют необходимые столбцы: {missing_columns}")
        sys.exit(1)

    # Очистка данных: замена пустых строк и '#NA' на pd.NA
    for col in ['name', 'title', 'sensor_parameters']:
        df[col] = df[col].replace(['', '#NA'], pd.NA).infer_objects(copy=False)

    # Проверка дубликатов guid
    duplicates = df[df.duplicated(subset=['guid'], keep=False)]
    if not duplicates.empty:
        print(f"Найдено {len(duplicates)} записей с дублирующимися guid:")
        print(duplicates[['guid', 'name', 'title']])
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
            elif col in ['guid', 'terminal_binging_guid', 'name', 'title', 
                        'sensor_parameters', 'author_guid', 'editor_guid']:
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
                # Числовые значения (sensor_type_id, unit_id)
                values.append(str(value))

        # Формирование SQL-запроса
        sql = f"""INSERT INTO terminal_sensors ({', '.join(required_columns)})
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