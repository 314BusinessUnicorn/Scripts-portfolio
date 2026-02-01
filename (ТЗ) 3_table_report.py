import pandas as pd

file_path = 'BD.xlsx' #имя файла (в той же папке со скриптом)

#Загрузка анкет без заголовков (header=None)
anketa1_raw = pd.read_excel(file_path, sheet_name='Анкета', header=None)
anketa2_raw = pd.read_excel(file_path, sheet_name='Анкета2', header=None)


# Функция обработки одной анкеты
def process_anketa(df_raw):
    # Берём константы ячеек
    kod_monitoringa = df_raw.iloc[0, 3]   #D1
    klaster = df_raw.iloc[1, 3]           #D2
    nazvanie_goroda = df_raw.iloc[1, 13]  #N2
    kod_konkurenta = df_raw.iloc[0, 13]   #N1
    konkurent = df_raw.iloc[0, 14]        #O1

    df = df_raw.iloc[2:].copy().reset_index(drop=True)   # Тянем заголовки (в анкетах они на 3й строке)

    df.columns = df.iloc[0] # Устанавливаем первую строку как заголовки
    df = df.iloc[1:].reset_index(drop=True)  # Убираем строку заголовков

    result = pd.DataFrame()  #Создаём результирующий датафрейм куда пойдут все данные для выгрузки

    result['Код мониторинга'] = [kod_monitoringa] * len(df)               # фиксированное значение D1
    result['кластер'] = [klaster] * len(df)                               # фиксированное из D2
    result['Код города'] = None                                           # не указан ни в примере ни в анкете
    result['Название города'] = [nazvanie_goroda] * len(df)               # фиксированное из N2
    result['Артикул Метро'] = df.get('SAP код товара', None)              # столбец 'SAP код товара' из анкеты
    result['Артикул МГБ'] = df.get('Код товара', None)                    # столбец 'Код товара' из анкеты
    result['Название артикула'] = df.get('Наименование товара', None)     # столбец 'Наименование товара' из анкеты
    result['Название артикула_site'] = None                               # не указан ни в примере ни в анкете
    result['Бренд'] = None                                                # не указан ни в примере ни в анкете
    result['Метод сбора'] = None                                          # не указан ни в примере ни в анкете
    result['Описание'] = df.get('Примечания для мониторинга', None)       # столбец 'Примечания для мониторинга' из анкеты
    result['Единица измерения цены Мetro'] = None                         # не указан ни в примере ни в анкете
    result['Вес Метро'] = None                                            # не указан ни в примере ни в анкете
    result['Вид упаковки'] = None                                         # не указан ни в примере ни в анкете
    result['Страна'] = None                                               # не указан ни в примере ни в анкете
    result['Код конкурента'] = [kod_konkurenta] * len(df)                 # фиксированное из N1 (в примере его нет, но похоже что он должен тянутся из анкеты)
    result['Конкурент'] = [konkurent] * len(df)                           # фиксированное из о1
    result['Категория'] = df.get('Группа текущая (код и название)', None) # Столбец 'Группа текущая (код и название)' из анкеты
    result['Подкатегория'] = df.get('Подкатегория', None)                 # столбец 'Подкатегория' (в примере его нет, но присутствует в анкете)

    return result

# Обработка обеих анкет
anketa1_processed = process_anketa(anketa1_raw)
anketa2_processed = process_anketa(anketa2_raw)

# Объединение обоих результатов
final = pd.concat([anketa1_processed, anketa2_processed], ignore_index=True)

# Удаляем полностью пустые строки (если есть)
final = final.dropna(how='all')

final.to_excel('result_for_test3.xlsx', index=False) # Сохраняем в файл 'result_for_test3.xlsx' в папку со скриптом

print("Файл сохранён: result_for_test3.xlsx")

#print("Первые 5 строк результата:")                #использовал для проверки, не влияет на результат
#print(final.head())