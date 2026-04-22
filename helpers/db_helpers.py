import psycopg2
from config.api_config import DB_CONFIG


def execute_sql_script(script_path):
    """Выполняет SQL скрипт и возвращает количество строк в таблице"""
    # Читаем SQL файл
    with open(script_path, 'r', encoding='utf-8') as file:
        sql = file.read()

    # Подключаемся к БД
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    try:
        cursor.execute(sql)
        conn.commit()

        # Считаем количество строк в таблице
        cursor.execute("SELECT COUNT(*) FROM series;")
        count = cursor.fetchone()[0]
        return count

    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()
