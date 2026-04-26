
"""
Версия для локального подключения
BASE_URL = "http://localhost/api/"
API_VERSION = "v1"

DB_CONFIG = {
    'host': '127.0.0.1',
    'port': 5432,
    'database': 'my-shows-rating',
    'user': 'postgres',
    'password': '123456'
}
"""

"""
Версия подключения для контейнера
"""
BASE_URL = "http://msr-backend:8000/api/"
API_VERSION = "v1"

DB_CONFIG = {
    'host': 'msr-db',
    'port': 5432,
    'database': 'my-shows-rating',
    'user': 'postgres',
    'password': '123456'
}