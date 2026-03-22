import requests
from config.api_config import BASE_URL, API_VERSION
import random
import string

def generate_random_string(length=8):
    """Генерирует случайную строку"""
    chars = string.ascii_letters + string.digits
    result=''.join(random.choices(chars, k=length))
    return result

def random_rating():
    """Генерирует случайное целое число от 1 до 10"""
    return random.randint(1, 10)

def create_serial(name_length=8):
    """Создает словарь с случайным именем и рейтингом сериала"""
    name = generate_random_string(name_length)
    return {
        "name": name,
        "photo": "https://avatars.mds.yandex.net/get-kinopoisk-image/1773646/21324634-7afd-4443-8ac4-5c4097ac5b6c/600x900",
        "rating": random_rating(),
        "status": "watched",
        "review": "Мне понравился. Современный и с юмором"
    }

def add_serial():
    """Добавляет в БД сериал с случайным именем и рейтингом"""
    response = requests.post(
        BASE_URL + API_VERSION + "/series/",
        json=create_serial()
    )
