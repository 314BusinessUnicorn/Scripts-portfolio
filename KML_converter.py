import lxml.etree as ET
import glob


def should_copy_placemark(placemark):
    """Удаляем description"""
    description = placemark.find('.//{http://www.opengis.net/kml/2.2}description')
    if description is not None:
        placemark.remove(description)

    """Проверяет Placemark на соответствие требованиям."""
    extended_data = placemark.find('.//{http://www.opengis.net/kml/2.2}ExtendedData')
    if extended_data is None:
        return False

    # Список разрешенных имен данных
    allowed_data_names = {"name", "calculated_area", "crop_name", "current_crop_name", "current_year_sowing_date",
                          "current_year_harvesting_date"}
    data_elements = extended_data.findall('.//{http://www.opengis.net/kml/2.2}Data')

    # Создаем новый ExtendedData только с разрешенными Data элементами
    new_extended_data = ET.Element('{http://www.opengis.net/kml/2.2}ExtendedData')
    for data in data_elements:
        if data.attrib['name'] in allowed_data_names:
            new_extended_data.append(data)

    # Удаляем старый ExtendedData и добавляем обновленный
    placemark.remove(extended_data)
    placemark.append(new_extended_data)

    return True

def remove_prefixes(element):
    """Удаляет префиксы из тегов в элементе."""
    for el in element.getchildren():
        remove_prefixes(el)  # Рекурсивно обрабатываем дочерние элементы
        el.tag = el.tag.split('}')[-1]  # Удаляем префикс

def extract_and_combine_placemarks(kml_files, output_file):
    """Извлекает Placemarks из списка .kml файлов и объединяет их в один .kml файл."""
    kml = ET.Element('{http://www.opengis.net/kml/2.2}kml')
    document = ET.SubElement(kml, '{http://www.opengis.net/kml/2.2}Document')

    for kml_file in kml_files:
        try:
            # Парсим KML файл
            tree = ET.parse(kml_file)
            root = tree.getroot()

            # Удаляем теги outerBoundaryIs и innerBoundaryIs
            for polygon in root.findall('.//{http://www.opengis.net/kml/2.2}Polygon'):
                outer_boundary = polygon.find('{http://www.opengis.net/kml/2.2}outerBoundaryIs')
                inner_boundary = polygon.find('{http://www.opengis.net/kml/2.2}innerBoundaryIs')

                if outer_boundary is not None:
                    polygon.remove(outer_boundary)
                if inner_boundary is not None:
                    polygon.remove(inner_boundary)

            placemarks = root.findall('.//{http://www.opengis.net/kml/2.2}Placemark')
            for placemark in placemarks:
                if should_copy_placemark(placemark):
                    # Клонируем placemark, чтобы избежать проблем с пространствами имен
                    new_placemark = ET.Element('{http://www.opengis.net/kml/2.2}Placemark',
                                               nsmap={None: "http://www.opengis.net/kml/2.2"})
                    new_placemark.extend(placemark)
                    document.append(new_placemark)
        except ET.XMLSyntaxError as e:
            print(f"Ошибка при обработке файла {kml_file}: {e}")
        except Exception as e:
            print(f"Неизвестная ошибка при обработке файла {kml_file}: {e}")

    # Удаляем префиксы из тегов в итоговом документе
    remove_prefixes(kml)

    tree = ET.ElementTree(kml)
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

if __name__ == "__main__":
    kml_files = glob.glob('*.kml')
    if not kml_files:
        print("Не найдено .kml файлов в текущей директории.")
    else:
        output_file = '1_Done.kml'
        extract_and_combine_placemarks(kml_files, output_file)
        print(f"Итоговый файл {output_file} успешно создан.")