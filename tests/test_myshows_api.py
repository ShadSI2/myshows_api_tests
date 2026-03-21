import requests
from http import HTTPStatus

from config.api_config import BASE_URL, API_VERSION
from helpers.api_helpers import create_serial


def test__get_series__(create_and_delete_serial):
    response = requests.get(
        BASE_URL + API_VERSION + "/series"
    )
    body = response.json()
    assert response.status_code == HTTPStatus.OK


def test__add_series__(delete_all_series):
    response = requests.post(
        BASE_URL + API_VERSION + "/series/",
        json=create_serial()
    )
    body = response.json()
    assert response.status_code == HTTPStatus.CREATED
