import pytest
import requests
from http import HTTPStatus
from jsonschema import validate
from config.api_config import BASE_URL, API_VERSION
from helpers.api_helpers import create_serial
from data.api_variables import SERIES_SCHEMA


def test__get_series__(create_and_delete_serials):
    """Тест получения списка сериалов (фикстура создает и удаляет 5 сериалов)"""
    response = requests.get(
        BASE_URL + API_VERSION + "/series"
    )
    body = response.json()
    assert response.status_code == HTTPStatus.OK


def test__add_series__(delete_all_series):
    """Тест добавления сериала с последующим удалением всех сериалов через фикстуру"""
    response = requests.post(
        BASE_URL + API_VERSION + "/series/",
        json=create_serial()
    )
    body = response.json()
    assert response.status_code == HTTPStatus.CREATED
    assert 'id' in body  # Проверяем, что ID вернулся


@pytest.mark.parametrize("name", [
    "The Boys",
    "Пацаны",
], ids=["latin symbols", "cyrillic symbols"])
def test_put_series(create_and_delete_1_serial, name):
    """Тест обновления сериала с параметризированным именем"""

    # Создаем сериал и получаем его ID
    serial_id = create_and_delete_1_serial()

    # Подготавливаем данные для обновления
    updated_serial_data = {
        "name": name,
        "photo": "https://avatars.mds.yandex.net/get-kinopoisk-image/1773646/21324634-7afd-4443-8ac4-5c4097ac5b6c/600x900",
        "rating": 10,
        "status": "watching",
        "review": "Обновленная рецензия"
    }

    # Отправляем PUT запрос для обновления
    response = requests.put(
        BASE_URL + API_VERSION + f"/series/{serial_id}",
        json=updated_serial_data
    )
    assert response.status_code == HTTPStatus.OK

    # Проверяем, что имя обновилось
    updated_serial = response.json()
    assert updated_serial['id'] == serial_id
    assert updated_serial['name'] == name


@pytest.mark.parametrize(
    "setup_db, expected_count",
    [
        ("insert_0_series.sql", 0),
        ("insert_1_series.sql", 1),
        ("insert_3_series.sql", 3),
    ],
    ids=["0_series", "1_series", "3_series"],
    indirect=["setup_db"]
)
def test_get_series(setup_db, expected_count):
    """Тест получения списка сериалов с разным наполнением БД"""

    # Проверяем что БД наполнилась правильно
    db_count = setup_db
    assert db_count == expected_count

    # Делаем запрос к API
    response = requests.get(BASE_URL + API_VERSION + "/series")

    # Проверяем статус
    assert response.status_code == HTTPStatus.OK

    data = response.json()

    # Проверяем количество элементов в ответе
    assert len(data) == expected_count

    # Проверяем соответствие схеме
    validate(instance=data, schema=SERIES_SCHEMA)

    # Дополнительные проверки для непустого ответа
    if expected_count > 0:
        for item in data:
            # Проверяем наличие обязательных полей
            assert 'id' in item
            assert 'name' in item
            assert 'status' in item

            # Проверяем что status имеет правильное значение
            assert item['status'] in ['watching', 'watched', 'will_watch']

            # Проверяем типы данных
            assert isinstance(item['id'], int)
            assert isinstance(item['name'], str)

            # Если есть rating, проверяем что это число
            if item.get('rating') is not None:
                assert isinstance(item['rating'], int)
                assert 1 <= item['rating'] <= 10
