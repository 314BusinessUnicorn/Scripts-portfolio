import xml.etree.ElementTree as ET
import glob

def process_kml(input_file, output_file):
    """
    Обрабатывает .kml файл с нестандартной структурой и создает новый .kml файл со стандартной структурой.
    """

    tree = ET.parse(input_file)
    root = tree.getroot()

    # Находим Schema (может быть вложенным)
    schema = root.find('.//{http - FORBIDDEN - www.opengis.net/kml/2.2}Schema')
    if schema is None:
        raise ValueError("Схема не найдена в файле KML")

    # Извлекаем данные из Schema
    fields = schema.findall('.//{http - FORBIDDEN - www.opengis.net/kml/2.2}SimpleField')
    field_names = [field.get('name') for field in fields]

    # Создаем новый Document
    new_document = ET.Element('Document')
    new_document.tag = '{http - FORBIDDEN - www.opengis.net/kml/2.2}Document'
    new_document.set('id', 'root_doc')

    # Добавляем Placemarks
    for placemark in root.findall('.//{http - FORBIDDEN - www.opengis.net/kml/2.2}Placemark'):
        # Создаем новый Placemark
        new_placemark = ET.Element('Placemark')
        new_placemark.tag = '{http - FORBIDDEN - www.opengis.net/kml/2.2}Placemark'

        # Копируем стиль
        style_url = placemark.get('styleUrl')
        if style_url:
            new_placemark.set('styleUrl', style_url)

        # Создаем новый ExtendedData с информацией из SchemaData
        new_extended_data = ET.Element('ExtendedData')
        new_extended_data.tag = '{http - FORBIDDEN - www.opengis.net/kml/2.2}ExtendedData'

        for field_name in field_names:
            simple_data = placemark.find('.//{http - FORBIDDEN - www.opengis.net/kml/2.2}SchemaData/{http - FORBIDDEN - www.opengis.net/kml/2.2}SimpleData[@name="%s"]' % field_name)
            if simple_data is not None:
                new_simple_data = ET.Element('Data')
                new_simple_data.tag = '{http - FORBIDDEN - www.opengis.net/kml/2.2}Data'
                new_simple_data.set('name', field_name)
                new_simple_data.text = simple_data.text
                new_extended_data.append(new_simple_data)

        # Добавляем новый ExtendedData в Placemark
        new_placemark.append(new_extended_data)

        # Копируем Polygon
        polygon = placemark.find('.//{http - FORBIDDEN - www.opengis.net/kml/2.2}Polygon')
        if polygon is not None:
            new_placemark.append(polygon)

        # Добавляем Placemark в Document
        new_document.append(new_placemark)

    # Создаем новый корневой элемент kml
    new_kml = ET.Element('kml')
    new_kml.tag = '{http - FORBIDDEN - www.opengis.net/kml/2.2}kml'
    new_kml.set('xmlns', 'http - FORBIDDEN - www.opengis.net/kml/2.2')
    new_kml.append(new_document)

    # Сохраняем новый kml файл
    tree = ET.ElementTree(new_kml)
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

# Пример использования:
input_file = 'shapedata.kml'
output_file = 'standard.kml'
process_kml(input_file, output_file)
