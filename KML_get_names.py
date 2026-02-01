import os
import xml.etree.ElementTree as ET


def extract_names_from_kml(file_path):
    tree = ET.parse(file_path)
    root = tree.getroot()
    namespaces = {'kml': 'http://www.opengis.net/kml/2.2'}

    names = []
    for placemark in root.findall('.//kml:Placemark', namespaces):
        name = placemark.find('kml:name', namespaces)
        if name is not None:
            names.append("'" + name.text + "'")

    return ", ".join(names)


# Получить путь к директории с скриптом
dir_path = os.path.dirname(os.path.realpath(__file__))

# Собрать названия всех .kml файлов
for file in os.listdir(dir_path):
    if file.endswith(".kml"):
        file_path = os.path.join(dir_path, file)
        names_string = extract_names_from_kml(file_path)
        print(f"{file}: {names_string}")