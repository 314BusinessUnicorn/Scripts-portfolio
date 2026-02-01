import xml.etree.ElementTree as ET
import uuid
import sys
import os

def clean_kml(input_file, output_file):
    # Парсим входной KML файл
    try:
        tree = ET.parse(input_file)
    except ET.ParseError as e:
        print(f"Ошибка парсинга KML файла: {e}")
        sys.exit(1)
    
    root = tree.getroot()
    
    # Пространство имен для KML
    ns = {'kml': 'http://www.opengis.net/kml/2.2'}
    
    # Создаем новый KML документ
    new_root = ET.Element('kml', xmlns="http://www.opengis.net/kml/2.2")
    document = ET.SubElement(new_root, 'Document')
    
    # Добавляем стиль из примера
    style = ET.SubElement(document, 'Style', id="PolyStyle")
    line_style = ET.SubElement(style, 'LineStyle')
    ET.SubElement(line_style, 'color').text = 'ff000000'
    ET.SubElement(line_style, 'width').text = '1'
    poly_style = ET.SubElement(style, 'PolyStyle')
    ET.SubElement(poly_style, 'color').text = 'ff3b3b3b'
    ET.SubElement(poly_style, 'fill').text = 'normal'
    
    # Обрабатываем каждый Placemark
    for placemark in root.findall('.//kml:Placemark', ns):
        new_placemark = ET.SubElement(document, 'Placemark')
        
        # Копируем название (name)
        name = placemark.find('kml:name', ns)
        if name is not None:
            ET.SubElement(new_placemark, 'name').text = name.text
        
        # Копируем описание (description)
        description = placemark.find('kml:description', ns)
        if description is not None:
            ET.SubElement(new_placemark, 'description').text = description.text
        
        # Копируем координаты из Polygon
        polygon = placemark.find('.//kml:Polygon', ns)
        if polygon is not None:
            new_polygon = ET.SubElement(new_placemark, 'Polygon')
            outer_boundary = ET.SubElement(new_polygon, 'outerBoundaryIs')
            linear_ring = ET.SubElement(outer_boundary, 'LinearRing')
            coordinates = polygon.find('.//kml:coordinates', ns)
            if coordinates is not None:
                ET.SubElement(linear_ring, 'coordinates').text = coordinates.text
        
        # Добавляем ссылку на стиль
        ET.SubElement(new_placemark, 'styleUrl').text = '#PolyStyle'
    
    # Сохраняем новый KML файл
    new_tree = ET.ElementTree(new_root)
    new_tree.write(output_file, encoding='utf-8', xml_declaration=True)
    print(f"Файл успешно сохранен как {output_file}")

def main():
    input_file = "input.kml"
    output_file = "output.kml"
    
    if not os.path.exists(input_file):
        print(f"Входной файл {input_file} не найден")
        sys.exit(1)
    
    clean_kml(input_file, output_file)

if __name__ == "__main__":
    main()