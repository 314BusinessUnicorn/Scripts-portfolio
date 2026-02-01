import pandas as pd
import sys

# Параметры
input_file = "users_dev.xlsx"
output_sql_file = "update_ext_id.sql"
company_guid = "bda69601-5a72-4df6-85d6-620087d2512e"  # Указываем company_guid для второй компании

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

    # Очистка данных: удаление записей, где ext_id пустой или '#NA'
    df['ext_id'] = df['ext_id'].replace('#NA', pd.NA)
    non_empty_ext_id = df['ext_id'].notna() & (df['ext_id'].str.strip() != '')
    filtered_df = df[non_empty_ext_id][['email', 'ext_id', 'company_guid']].copy()

    print(f"Строк с непустым ext_id: {len(filtered_df)}")

    # Проверка наличия email
    missing_email = filtered_df['email'].isna() | (filtered_df['email'].str.strip() == '')
    if missing_email.any():
        print(f"Предупреждение: найдено {missing_email.sum()} записей с пустым email:")
        print(filtered_df[missing_email][['email', 'ext_id']])

    # Проверка дубликатов ext_id для company_guid
    duplicates = filtered_df[filtered_df.duplicated(subset=['ext_id', 'company_guid'], keep=False)]
    if not duplicates.empty:
        print(f"Найдено {len(duplicates)} записей с дублирующимися ext_id для company_guid:")
        print(duplicates[['email', 'ext_id', 'company_guid']])
        # Оставляем только первую запись для каждой комбинации ext_id и company_guid
        filtered_df = filtered_df.drop_duplicates(subset=['ext_id', 'company_guid'], keep='first')
        print(f"После удаления дубликатов осталось строк: {len(filtered_df)}")

    # Генерация SQL-запросов
    sql_queries = []
    for _, row in filtered_df.iterrows():
        if pd.isna(row['email']) or row['email'].strip() == '':
            continue  # Пропускаем записи без email
        email = row['email'].replace("'", "''")  # Экранирование одинарных кавычек
        ext_id = row['ext_id'].replace("'", "''")
        sql = f"""UPDATE users
SET ext_id = '{ext_id}'
WHERE company_guid = '{company_guid}'
AND email = '{email}';"""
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