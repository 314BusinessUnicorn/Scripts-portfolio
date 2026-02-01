import xml.etree.ElementTree as ET
import json
import sys
import os
import uuid
from datetime import datetime, timedelta
from shapely.geometry import Polygon

def calculate_area(coordinates):
    # Преобразуем координаты
    coords = []
    for coord in coordinates.split():
        lon, lat, *_ = coord.split(',')
        coords.append((float(lon), float(lat)))
    
    # Создаём полигон и вычисляем площадь в гектарах
    poly = Polygon(coords)
    # Приближённое преобразование градусов в метры
    lat = coords[0][1]
    meters_per_degree = 111000 * abs(poly.centroid.y / 90)
    area_m2 = poly.area * (meters_per_degree ** 2)
    area_hectares = area_m2 / 10000
    return round(area_hectares, 6)

def kml_to_api(input_file, output_file):
    # Парсим KML-файл
    try:
        tree = ET.parse(input_file)
    except ET.ParseError as e:
        print(f"Ошибка парсинга KML файла: {e}")
        sys.exit(1)
    
    root = tree.getroot()
    ns = {'kml': 'http://www.opengis.net/kml/2.2'}
    
    # Список superfields
    superfields = []
    
    # Обрабатываем Placemark
    for placemark in root.findall('.//kml:Placemark', ns):
        # Данные для field
        field = {}
        
        # Название участка
        name = placemark.find('kml:name', ns)
        field_name = name.text if name is not None else f"Field_{uuid.uuid4().hex[:8]}"
        field['name'] = field_name
        
        # Уникальный ID поля
        field['field_ext_id'] = f"{uuid.uuid4().hex}"
        
        # Координаты в формате WKT
        coordinates = placemark.find('.//kml:coordinates', ns)
        if coordinates is not None:
            coords_text = coordinates.text.strip()
            coords = []
            for coord in coords_text.split():
                lon, lat, *_ = coord.split(',')
                coords.append(f"{lon} {lat}")
            field['contour'] = f"POLYGON (({', '.join(coords)}))"
            
            # Вычисляем площадь
            field['area_etalon_hectare'] = calculate_area(coords_text)
        else:
            field['contour'] = "POLYGON (())"
            field['area_etalon_hectare'] = 0.0
        
        # Фиксированные значения для дат
        current_time = datetime.now()
        field['start_datetime'] = current_time.strftime("%Y-%m-%dT%H:%M:%S.000")
        field['end_datetime'] = (current_time + timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%S.000")
        
        # Фиксированные значения для field
        field['seasons'] = 31
        field['seasons_history'] = 31
        field['soil_type_id'] = None
        field['soil_structure_id'] = None
        field['company_guid'] = "d8d1bdad-6ef4-4e33-835b-f0d55aaef43c" #компания
        
        # Формируем superfield
        superfield = {
            "superfield_ext_id": f"{uuid.uuid4().hex}",
            "name": field_name,
            "structure_guid": "c18f4bea-894d-4d3c-a578-cd08bc28d7b9", #хозяйство
            "superfield_responsibles_guids": None,
            "superfield_tags": ["string"],
            "fields": [field]
        }
        
        superfields.append(superfield)
    
    #Запись в файл
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(superfields, f, ensure_ascii=False, indent=4)
        print(f"API запрос успешно сохранён в {output_file}")
    except Exception as e:
        print(f"Ошибка при записи файла: {e}")
        sys.exit(1)

def main():
    input_file = "input.kml"
    output_file = "output.txt"

    if not os.path.exists(input_file):
        print(f"Входной файл {input_file} не найден")
        sys.exit(1)
    
    kml_to_api(input_file, output_file)

if __name__ == "__main__":
    main()