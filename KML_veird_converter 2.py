import xml.etree.ElementTree as ET

def process_kml(input_file, output_file):
    """
    Обрабатывает .kml файл с нестандартной структурой и создает новый .kml файл со стандартной структурой.
    Поддерживает файлы с/без Schema, исключает элементы <Point> и убирает префиксы ns0.
    """
    # Пространство имен KML
    ns = {'kml': 'http://www.opengis.net/kml/2.2'}

    # Регистрируем пространство имен без префикса для корректного вывода
    ET.register_namespace('', 'http://www.opengis.net/kml/2.2')

    tree = ET.parse(input_file)
    root = tree.getroot()

    # Находим Schema (если есть)
    schema = root.find('.//kml:Schema', ns)
    field_names = []
    if schema is not None:
        fields = schema.findall('.//kml:SimpleField', ns)
        field_names = [field.get('name') for field in fields]

    # Создаем новый Document
    new_document = ET.Element('{http://www.opengis.net/kml/2.2}Document', {'id': 'root_doc'})

    # Обрабатываем все Placemark
    for placemark in root.findall('.//kml:Placemark', ns):
        new_placemark = ET.Element('{http://www.opengis.net/kml/2.2}Placemark')

        # Копируем атрибуты Placemark (например, styleUrl)
        for key, value in placemark.attrib.items():
            new_placemark.set(key, value)

        # Копируем имя
        name = placemark.find('kml:name', ns)
        if name is not None:
            new_name = ET.SubElement(new_placemark, '{http://www.opengis.net/kml/2.2}name')
            new_name.text = name.text

        # Обрабатываем ExtendedData из SchemaData (если есть)
        if field_names:
            schema_data = placemark.find('.//kml:SchemaData', ns)
            if schema_data is not None:
                new_extended_data = ET.Element('{http://www.opengis.net/kml/2.2}ExtendedData')
                for field_name in field_names:
                    simple_data = schema_data.find(f'.//kml:SimpleData[@name="{field_name}"]', ns)
                    if simple_data is not None:
                        new_data = ET.SubElement(new_extended_data, '{http://www.opengis.net/kml/2.2}Data', {'name': field_name})
                        new_data.text = simple_data.text
                if len(new_extended_data) > 0:
                    new_placemark.append(new_extended_data)

        # Копируем только Polygon (игнорируем Point)
        geometry = placemark.find('.//kml:Polygon', ns)
        if geometry is not None:
            new_placemark.append(geometry)

        # Добавляем Placemark в Document, только если он содержит Polygon
        if new_placemark.find('{http://www.opengis.net/kml/2.2}Polygon') is not None:
            new_document.append(new_placemark)

    # Создаем новый корневой элемент kml
    new_kml = ET.Element('{http://www.opengis.net/kml/2.2}kml', {'xmlns': 'http://www.opengis.net/kml/2.2'})
    new_kml.append(new_document)

    # Сохраняем новый файл
    tree = ET.ElementTree(new_kml)
    tree.write(output_file, encoding='utf-8', xml_declaration=True)

# Пример использования
input_file = 'shapedata.kml'
output_file = 'standard.kml'
process_kml(input_file, output_file)