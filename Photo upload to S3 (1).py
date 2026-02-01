# This is a sample Python script.

# Press ⌃R to execute it or replace it with your code.
# Press Double ⇧ to search everywhere for classes, files, tool windows, actions, and settings.



import os
import uuid
from pathlib import Path
import requests

def main():
    SOURCE_PATH = Path('F:/fmrus')
    PASSWORD = 'Dfktynby28!6'
    EMAIL = 'p.sviridov@agroassist.ru'

    files = os.listdir(SOURCE_PATH)
    image_files = [f for f in files if f.lower().endswith('.jpg')]

    print(f"📂 Найдено изображений к отправке: {len(image_files)}")

    if not image_files:
        print("❗ Нет изображений для отправки. Проверь папку и расширения файлов.")
        return

    try:
        response = requests.post(
            url='https://gateway-frontend.agroassist.ru/account/sign_in',
            json={"email": EMAIL, "password": PASSWORD}
        )
    except Exception as e:
        print(f"❌ Ошибка соединения с сервером: {e}")
        return

    print(f"🔐 Статус авторизации: {response.status_code}")
    print(f"Ответ авторизации: {response.text}")

    if response.status_code != 200:
        print("❌ Ошибка авторизации. Проверь email, пароль или URL.")
        return

    try:
        token_data = response.json()
        access_token = token_data.get('access_token')
        if not access_token:
            print("❌ В ответе нет access_token. Ответ сервера:", response.text)
            return
    except Exception as e:
        print(f"❌ Ошибка разбора JSON при авторизации: {e}")
        return

    session = requests.Session()
    session.headers.update({'x-token': access_token})

    for file_name in image_files:
        file_path = os.path.join(str(SOURCE_PATH), file_name)
        file_guid = str(uuid.uuid4())

        try:
            with open(file_path, 'rb') as f:
                response = session.post(
                    url='https://gateway-frontend.agroassist.ru/storage/images',
                    files={'file': (file_name, f, 'image/jpeg')},
                    data={
                        'file_guid': file_guid,
                        'file_name': file_name,
                        'needs_resize': 'true'
                    }
                )
            print(f"✅ Ответ для {file_name}: {response.status_code}")
            print(f"Ответ сервера: {response.text}")
        except Exception as e:
            print(f"❌ Ошибка при отправке {file_name}: {e}")

if __name__ == '__main__':
    main()

