import pandas as pd
import sys

# Параметры
input_file = "Прод ext_id.xlsx"
output_sql_file = "update_ext_id.sql"

try:
    # Попытка чтения как Excel-файл
    try:
        df = pd.read_excel(input_file, dtype={'ext_id': str})
        print("Файл успешно прочитан как Excel.")
    except Exception as e:
        print(f"Не удалось прочитать как Excel: {e}")
        # Попытка чтения как CSV с табуляцией
        try:
            df = pd.read_csv(input_file, sep='\t', encoding='utf-8', dtype={'ext_id': str}, on_bad_lines='warn')
            print("Файл прочитан как CSV с табуляцией.")
        except Exception as csv_e:
            print(f"Ошибка чтения как CSV: {csv_e}")
            sys.exit(1)

    # Проверка данных
    print(f"Всего строк в файле: {len(df)}")
    print(f"Столбцы в данных: {list(df.columns)}")

    # Проверка наличия необходимых столбцов
    required_columns = ['guid', 'ext_id']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        print(f"Ошибка: отсутствуют необходимые столбцы: {missing_columns}")
        sys.exit(1)

    # Очистка данных: удаление записей, где ext_id пустой или '#NA'
    df['ext_id'] = df['ext_id'].replace('#NA', pd.NA)
    non_empty_ext_id = df['ext_id'].notna() & (df['ext_id'].str.strip() != '')
    filtered_df = df[non_empty_ext_id][['guid', 'ext_id']].copy()

    print(f"Строк с непустым ext_id: {len(filtered_df)}")

    # Проверка наличия guid
    missing_guid = filtered_df['guid'].isna() | (filtered_df['guid'].str.strip() == '')
    if missing_guid.any():
        print(f"Предупреждение: найдено {missing_guid.sum()} записей с пустым guid:")
        print(filtered_df[missing_guid][['guid', 'ext_id']])

    # Проверка дубликатов ext_id
    duplicates = filtered_df[filtered_df.duplicated(subset=['ext_id'], keep=False)]
    if not duplicates.empty:
        print(f"Найдено {len(duplicates)} записей с дублирующимися ext_id:")
        print(duplicates[['guid', 'ext_id']])
        # Оставляем только первую запись для каждого ext_id
        filtered_df = filtered_df.drop_duplicates(subset=['ext_id'], keep='first')
        print(f"После удаления дубликатов осталось строк: {len(filtered_df)}")

    # Генерация SQL-запросов
    sql_queries = []
    for _, row in filtered_df.iterrows():
        if pd.isna(row['guid']) or row['guid'].strip() == '':
            continue  # Пропускаем записи без guid
        guid = row['guid'].replace("'", "''")  # Экранирование одинарных кавычек
        ext_id = row['ext_id'].replace("'", "''")
        sql = f"""UPDATE company_structures
SET ext_id = '{ext_id}'
WHERE guid = '{guid}';"""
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