import pytest
import requests
import allure
from http import HTTPStatus
from jsonschema import validate
from config.api_config import BASE_URL, API_VERSION
from fixtures.api_fixtures import api_session
from helpers.api_helpers import create_serial
from data.api_variables import SERIES_SCHEMA

@allure.title("Тест получения списка сериалов")
def test__get_series__(create_and_delete_serials, api_session):
    """Тест получения списка сериалов (фикстура создает и удаляет 5 сериалов)"""
    with allure.step("Получаем список сериалов из API"):
        response = api_session.get(
            BASE_URL + API_VERSION + "/series"
        )
        body = response.json()
    with allure.step("Проверяем статус код"):
        assert response.status_code == HTTPStatus.OK

@allure.title("Тест добавления сериала с последующим удалением всех сериалов через фикстуру")
def test__add_series__(delete_all_series, api_session):
    with allure.step("POST запрос на создание сериала"):
        response = api_session.post(
            BASE_URL + API_VERSION + "/series/",
            json=create_serial()
        )
        body = response.json()
    with allure.step("Проверяем статус код"):
        assert response.status_code == HTTPStatus.CREATED
    with allure.step("Проверяем, что ID вернулся в body"):
        assert 'id' in body


@pytest.mark.parametrize("name", [
    "The Boys",
    "Пацаны",
], ids=["latin symbols", "cyrillic symbols"])
@allure.title("Тест обновления сериала с параметризированным именем")
def test_put_series(create_and_delete_1_serial, name, api_session):
    with allure.step("Создаем сериал и получаем его ID"):
        serial_id = create_and_delete_1_serial()

    with allure.step("Подготавливаем данные для обновления"):
        updated_serial_data = {
            "name": name,
            "photo": "https://avatars.mds.yandex.net/get-kinopoisk-image/1773646/21324634-7afd-4443-8ac4-5c4097ac5b6c/600x900",
            "rating": 10,
            "status": "watching",
            "review": "Обновленная рецензия"
        }

    with allure.step("Отправляем PUT запрос для обновления"):
        response = api_session.put(
            BASE_URL + API_VERSION + f"/series/{serial_id}",
            json=updated_serial_data
    )

    with allure.step("Проверяем статус код"):
        assert response.status_code == HTTPStatus.OK

    with allure.step("Проверяем, что имя обновилось"):
        updated_serial = response.json()
        assert updated_serial['id'] == serial_id
        assert updated_serial['name'] == name

@allure.title("Тест получения списка сериалов с разным наполнением БД")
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
def test_get_series(setup_db, expected_count, api_session):
    with allure.step("Проверяем что БД наполнилась правильно"):
        db_count = setup_db
        assert db_count == expected_count

    with allure.step("Делаем GET запрос к API"):
        response = api_session.get(BASE_URL + API_VERSION + "/series")

    with allure.step("Проверяем статус код"):
        assert response.status_code == HTTPStatus.OK

    data = response.json()

    with allure.step("Проверяем количество элементов в ответе"):
        assert len(data) == expected_count

    with allure.step("Проверяем соответствие схеме"):
        validate(instance=data, schema=SERIES_SCHEMA)

    with allure.step("Дополнительные проверки для непустого ответа"):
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
