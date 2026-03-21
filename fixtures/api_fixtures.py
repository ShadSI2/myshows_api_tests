import pytest
import requests
from http import HTTPStatus
from config.api_config import BASE_URL, API_VERSION
from helpers.api_helpers import create_serial


@pytest.fixture()
def create_and_delete_serial():
    """Фикстура создает сериалы и удаляет их после теста"""
    created_ids = []  # Создаем пустой список
    for _ in range(5):
        response = requests.post(
            BASE_URL + API_VERSION + "/series/",
            json=create_serial()
        )  # Создаем 5 сериалов через функцию create_serial
        assert response.status_code == HTTPStatus.CREATED
        created_ids.append(response.json()['id'])  # добавляем ID в список
    yield created_ids

    for serial_id in created_ids:  # Удаляем все сериалы, ID которых были в списке
        response = requests.delete(BASE_URL + API_VERSION + f"/series/{serial_id}")
        assert response.status_code == 204


@pytest.fixture()
def delete_all_series():
    """Удаляет все сериалы из БД"""
    yield
    response = requests.get(BASE_URL + API_VERSION + "/series")
    body = response.json()
    for series in body:
        requests.delete(BASE_URL + API_VERSION + f"/series/{series['id']}")
