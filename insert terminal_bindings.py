import pandas as pd
import sys

# Параметры
input_file = "terminal_bindings.xlsx"
output_sql_file = "insert_script.sql"

try:
    # Попытка чтения как Excel-файл
    try:
        df = pd.read_excel(input_file, dtype={'guid': str, 'entity_guid': str, 'company_guid': str, 
                                             'author_guid': str, 'editor_guid': str, 'terminal_id': str})
        print("Файл успешно прочитан как Excel.")
    except Exception as e:
        print(f"Не удалось прочитать как Excel: {e}")
        # Попытка чтения как CSV с табуляцией
        try:
            df = pd.read_csv(input_file, sep='\t', encoding='utf-8', 
                             dtype={'guid': str, 'entity_guid': str, 'company_guid': str, 
                                    'author_guid': str, 'editor_guid': str, 'terminal_id': str}, 
                             on_bad_lines='warn')
            print("Файл прочитан как CSV с табуляцией.")
        except Exception as csv_e:
            print(f"Ошибка чтения как CSV: {csv_e}")
            sys.exit(1)

    # Проверка данных
    print(f"Всего строк в файле: {len(df)}")
    print(f"Столбцы в данных: {list(df.columns)}")

    # Проверка наличия необходимых столбцов
    required_columns = ['guid', 'entity_id', 'entity_guid', 'terminal_id', 'start_date', 
                        'end_date', 'company_guid', 'is_deleted', 'author_guid', 
                        'editor_guid', 'created_at', 'updated_at']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        print(f"Ошибка: отсутствуют необходимые столбцы: {missing_columns}")
        sys.exit(1)

    # Очистка данных: замена пустых строк и '#NA' на pd.NA
    for col in ['end_date']:
        df[col] = df[col].replace(['', '#NA'], pd.NA).infer_objects(copy=False)

    # Проверка дубликатов guid
    duplicates = df[df.duplicated(subset=['guid'], keep=False)]
    if not duplicates.empty:
        print(f"Найдено {len(duplicates)} записей с дублирующимися guid:")
        print(duplicates[['guid', 'entity_guid', 'terminal_id']])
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
            elif col in ['guid', 'entity_guid', 'company_guid', 'author_guid', 'editor_guid', 'terminal_id']:
                # Экранирование строковых значений
                escaped_value = str(value).replace("'", "''")
                values.append(f"'{escaped_value}'")
            elif col in ['start_date', 'end_date']:
                # Обработка дат
                if pd.isna(value) or value == '':
                    values.append('NULL')
                else:
                    values.append(f"'{value}'")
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
                # Числовые значения (entity_id)
                values.append(str(value))

        # Формирование SQL-запроса
        sql = f"""INSERT INTO terminal_bindings ({', '.join(required_columns)})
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