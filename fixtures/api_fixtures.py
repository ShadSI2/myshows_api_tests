import pytest
import requests
import allure
from http import HTTPStatus
from pathlib import Path
from config.api_config import BASE_URL, API_VERSION
from helpers.api_helpers import create_serial
from helpers.db_helpers import execute_sql_script
import os  # метод вставляет значения из оперативной памяти, которые лежат в .env
from helpers.api_helpers import ApiSession

@pytest.fixture(scope="session")
def api_token():
    pass
    # return os.getenv("TOKEN")

@pytest.fixture(scope="session")  # scope - переключатель когда должна действовать функция (session - на всю сессию)
def api_session(api_token):  # Создается функция, куда мы кладем авторизационный ключ и с помощью фикстуры активируем ее перед тестами
    with requests.Session() as myshows_session:
        # myshows_session.headers.update({"trainer_token": api_token})  # токен в .env
        yield ApiSession(myshows_session)  # Перенаправляем сессию в ApiSession from helpers.api_helpers


@allure.title("Фикстура создания и удаления 5 сериалов")
@pytest.fixture()
def create_and_delete_serials(api_session):
    """Создает сериалы и удаляет их после теста"""
    created_ids = []  # Создаем пустой список
    for _ in range(5):
        response = api_session.post(
            BASE_URL + API_VERSION + "/series/",
            json=create_serial()
        )  # Создаем 5 сериалов через функцию create_serial
        assert response.status_code == HTTPStatus.CREATED
        created_ids.append(response.json()['id'])  # добавляем ID в список
    yield created_ids

    for serial_id in created_ids:  # Удаляем все сериалы, ID которых были в списке
        response = api_session.delete(BASE_URL + API_VERSION + f"/series/{serial_id}")
        assert response.status_code == HTTPStatus.NO_CONTENT  # 204


@allure.title("Фикстура удаления всех сериалов")
@pytest.fixture()
def delete_all_series(api_session):
    """Удаляет все сериалы из БД"""
    yield
    response = api_session.get(BASE_URL + API_VERSION + "/series")
    body = response.json()
    for series in body:
        api_session.delete(BASE_URL + API_VERSION + f"/series/{series['id']}")


@allure.title("Фикстура создания и удаления 1 сериала")
@pytest.fixture()
def create_and_delete_1_serial(api_session):
    """Создает сериал и удаляет его после теста"""
    created_ids = []  # Создаем пустой список

    def _create_serial():
        """Внутренняя функция для создания сериала"""
        response = api_session.post(
            BASE_URL + API_VERSION + "/series/",
            json=create_serial()
        )
        assert response.status_code == HTTPStatus.CREATED
        serial_id = response.json()['id']
        created_ids.append(serial_id)
        return serial_id

    yield _create_serial

    # Удаляем созданный сериалы, ID которых попали в список
    for serial_id in created_ids:
        response = api_session.delete(BASE_URL + API_VERSION + f"/series/{serial_id}")
        assert response.status_code == HTTPStatus.NO_CONTENT  # 204


@allure.title("Фикстура для наполнения БД из SQL файла")
@pytest.fixture()
def setup_db(request):
    """Фикстура для наполнения БД из SQL файла"""
    # Получаем имя файла из параметра
    sql_file = request.param

    # Формируем путь к SQL файлу
    sql_path = Path(__file__).parent.parent / "data" / sql_file

    # Выполняем скрипт и получаем количество строк
    row_count = execute_sql_script(sql_path)

    yield row_count

    # После теста очищаем таблицу
    clear_sql_path = Path(__file__).parent.parent / "data" / "insert_0_series.sql"
    execute_sql_script(clear_sql_path)
