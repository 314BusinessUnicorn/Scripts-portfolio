import fiona
import os
import simplekml
import zipfile
import shutil

def convert_shapefile_to_kml_fiona(shapefile_path, kml_path):
    """
        shapefile_path (str): Путь к файлу шейп-файла (.shp).
        kml_path (str): Путь для сохранения KML-файла.
    """
    try:
        with fiona.open(shapefile_path, 'r') as source:
            kml = simplekml.Kml()

            for feature in source:
                geometry = feature['geometry']
                properties = feature['properties']

                if geometry['type'] == 'Point':
                    pnt = kml.newpoint(coords=[(geometry['coordinates'][0], geometry['coordinates'][1])])
                    for key, value in properties.items():
                        pnt.extendeddata.newdata(key, value)

                elif geometry['type'] == 'Polygon':
                    polygon_coords = geometry['coordinates'][0]
                    pol = kml.newpolygon(outerboundaryis=polygon_coords)
                    for key, value in properties.items():
                        pol.extendeddata.newdata(key, value)

                elif geometry['type'] == 'MultiPolygon':
                    for polygon_coords in geometry['coordinates']:
                        pol = kml.newpolygon(
                            outerboundaryis=polygon_coords[0])
                        for key, value in properties.items():
                            pol.extendeddata.newdata(key, value)

                elif geometry['type'] == 'LineString':
                    linestring_coords = geometry['coordinates']
                    lin = kml.newlinestring(coords=linestring_coords)
                    for key, value in properties.items():
                        lin.extendeddata.newdata(key, value)
                else:
                    print(f"Unsupported geometry type: {geometry['type']}")

            kml.save(kml_path)
            print(f"Successfully converted {shapefile_path} to {kml_path} (Fiona)")

    except fiona.errors.DriverError as e:
        print(f"Error reading shapefile {shapefile_path} (Fiona): {e}")
    except Exception as e:
        print(f"An error occurred (Fiona): {e}")


def process_shapefiles_in_directory_fiona(directory):
    """
    Обрабатывает все shapefiles найденные в указанном каталоге,
    включая те, что находятся в подкаталогах, и те, что содержатся в
    zip-архивов. Конвертирует каждый найденный shapefile в формат KML с помощью Fiona.
    """
    import zipfile
    import shutil

    for item in os.listdir(directory):
        item_path = os.path.join(directory, item)

        if os.path.isdir(item_path):
            process_shapefiles_in_directory_fiona(item_path) # Recursive

        elif item.endswith(".zip"):
            try:
                with zipfile.ZipFile(item_path, 'r') as zip_ref:
                    extract_dir = os.path.join(directory, "temp_extract")
                    os.makedirs(extract_dir, exist_ok=True)
                    for extracted_file in os.listdir(extract_dir):
                        file_path = os.path.join(extract_dir, extracted_file)
                        try:
                            if os.path.isfile(file_path) or os.path.islink(file_path):
                                os.unlink(file_path)
                            elif os.path.isdir(file_path):
                                shutil.rmtree(file_path)
                        except Exception as e:
                            print(f"Warning: Could not remove temporary directory {file_path}: {e}")

                    zip_ref.extractall(extract_dir)

                    for extracted_file in os.listdir(extract_dir):
                        if extracted_file.endswith(".shp"):
                            shp_path = os.path.join(extract_dir, extracted_file)
                            kml_file = os.path.splitext(item)[0] + ".kml"
                            kml_path = os.path.join(directory, kml_file)
                            convert_shapefile_to_kml_fiona(shp_path, kml_path)
                    import shutil
                    try:
                        shutil.rmtree(extract_dir)
                    except Exception as e:
                        print(f"Warning: Could not remove temporary directory {extract_dir}: {e}")

            except zipfile.BadZipFile as e:
                print(f"Error: Could not open zip file {item_path}: {e}")
            except Exception as e:
                print(f"An error occurred while processing zip file {item_path}: {e}")

        elif item.endswith(".shp"):
            shp_path = item_path
            kml_file = os.path.splitext(item)[0] + ".kml"
            kml_path = os.path.join(directory, kml_file)
            convert_shapefile_to_kml_fiona(shp_path, kml_path)


directory_to_process = "." #папка хранения архива (сейчас корневая), можно указать свой путь
process_shapefiles_in_directory_fiona(directory_to_process)