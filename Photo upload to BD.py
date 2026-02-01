import csv
import uuid
import shutil
 
 
def process():
source_image_files_dir = 'images'
source_filename = "input_data.csv"
report_guid = '4b285c80-f560-417a-9259-7a827928a968'
 
dest_images_dir = 'images_new'
 
result_filename = "result.sql"
min = 11
 
with open(result_AG_5710_filename, "w") as dest_file:
with open(source_filename, 'r') as source_file:
# open csv reader
csv_reader = csv.reader(source_file, delimiter=';')
# next(csv_reader)
dest_file.write(f"BEGIN;\n")
for line in csv_reader:
print(line)
fact_point_guid = line[0]
pipeline_id = line[1]
source_file_name = line[2]
if source_file_name == '':
continue
# file_name = line[3]
 
# # переименовываем файлы. Генерим для каждого файла свой guid
file_name = f'{uuid.uuid4()}.jpg'
dest_file.write(f"-- {fact_point_guid},{pipeline_id},{source_file_name},{file_name}\n")
shutil.copyfile(f"{source_image_files_dir}/{source_file_name}", f"{dest_images_dir}/{file_name}")
 
# Генерим инсерты
 
# images:
dest_file.write(f"\n-- {source_file_name}\n")
dest_file.write(f"\nINSERT INTO images (image_path) VALUES ('{file_name}') ON CONFLICT DO NOTHING;\n")
 
# report_images:
dest_file.write(f"\nINSERT INTO report_images (guid, report_guid, report_data_guid, sort, image_path, point_guid, comment, is_drone, report_attribute_guid) VALUES ('{uuid.uuid4()}', '{report_guid}', null, (select max(sort)+1 FROM report_images WHERE report_guid='{report_guid}'), '{file_name}', null, null, true, null);\n")
 
# recognitions:
if pipeline_id:
dest_file.write(f"\ninsert into recognitions (guid, image_path, pipeline_id, fact_point_guid, report_guid, created_datetime, done_datetime, backend, phenophase_id, phenophase_confidence) values ('{uuid.uuid4()}', '{file_name}', 2, '{fact_point_guid}', '{report_guid}', '2023-04-06 08:{min%60}:09.866913', null, 'server', null, null);\n")
 
# flight_mission_fact_points:
dest_file.write(f"\nUPDATE flight_mission_fact_points SET image_path='{file_name}' WHERE guid='{fact_point_guid}';\n")
min += 1
 
dest_file.write(f"\nCOMMIT;")
 
if __name__ == '__main__':
process()