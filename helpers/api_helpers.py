import requests
from config.api_config import BASE_URL, API_VERSION
import random
import string
import json
import time
import allure
from http import HTTPStatus
from requests import Session


class ApiSession:
    """Сделали класс, через который проходят все запросы.
    Если есть ошибка превышения лимита, ожидаем 1 секунду до повторения"""
    def __init__(self, session: Session):
        self.session = session

    def _send(self, method: str, url: str, **kwargs):
        """Если в ответ мы получаем превышение лимита запросов, то ждем 1 секунду и повторяем запрос. До 5 сек"""
        timestamp = time.time() + 5
        while time.time() < timestamp:
            response = self.session.request(method = method, url = url, **kwargs)
            """Настройка детальной информации о запросе и ответе в allure"""
            if isinstance(response.request.body, bytes):
                body = response.request.body.decode(encoding="utf-8")
            else:
                body = response.request.body

            # обход пустых ответов
            try:
                resp_body = json.dumps(response.json(), indent=4, ensure_ascii=False)
            except:
                resp_body = response.text if response.text else "(пустой ответ)"

            allure.attach(
                body=f"Request:\n"
                     f"URL: {response.request.url}\n"
                     f"Headers: {json.dumps(dict(response.request.headers), indent=4, ensure_ascii=False)}\n"
                     f"Body: {json.dumps(body, indent=4, ensure_ascii=False)}\n\n"
                     f"Response:\n"
                     f"Status code: {response.status_code}\n"
                     f"Headers: {json.dumps(dict(response.headers), indent=4, ensure_ascii=False)}\n"
                     f"Body: {resp_body}\n",
                name="Детальная информация о запросе и ответе",
                attachment_type=allure.attachment_type.TEXT,
            )

            # обход пустых ответов
            try:
                response_body = response.json()
            except:
                response_body = {}

            if response.status_code == HTTPStatus.BAD_REQUEST and response_body["message"] == "Лимит запросов превышен":
                time.sleep(1)
            else:
                break
        else:
            raise AssertionError("запрос не прошел rate limiter")
        return response

    @allure.step("GET-запрос к адресу {url}")
    def get(self, url: str, params: dict | None = None):
        return self._send("GET", url = url, params = params)

    @allure.step("POST-запрос к адресу {url}")
    def post(self, url: str, params: dict | None = None, json: dict | None = None):
        return self._send("POST", url = url, params = params, json = json)

    @allure.step("PUT-запрос к адресу {url}")
    def put(self, url: str, params: dict | None = None, json: dict | None = None):
        return self._send("PUT", url = url, params = params, json = json)

    @allure.step("PATCH-запрос к адресу {url}")
    def patch(self, url: str, params: dict | None = None, json: dict | None = None):
        return self._send("PATCH", url = url, params = params, json = json)

    @allure.step("DELETE-запрос к адресу {url}")
    def delete(self, url: str, params: dict | None = None, json: dict | None = None):
        return self._send("DELETE", url = url, params = params, json = json)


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

def add_serial(api_session):
    """Добавляет в БД сериал с случайным именем и рейтингом"""
    response = api_session.post(
        BASE_URL + API_VERSION + "/series/",
        json=create_serial()
    )