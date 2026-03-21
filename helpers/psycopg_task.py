# 7.1 Создание клиента для работы с БД
import psycopg
from psycopg.rows import dict_row  # чтобы получать результаты запросов в виде словарей
import tabulate  # для вывода таблиц
import random  # для случайного выбора при равной атаке
from datetime import datetime  # для фиксации времени битвы

class BattlePanel:
    """
    Задание сделано по аналогии с лекцией.
    Все основные функции подтянуты в панельку для пользователя, которую сделали классом
    """

    def __init__(self, conn_params):
        """Параметры по умолчанию None, кроме параметров подключения к БД"""
        self.conn_params = conn_params
        self.conn = None
        self.pokemon1 = None
        self.pokemon2 = None
        self.trainer1_id = None
        self.trainer2_id = None

    def connect(self):
        """Функция подключения к БД с передачей параметров для подключения и настройкой возвращать словари"""
        try:
            self.conn = psycopg.connect(**self.conn_params, row_factory=dict_row)
            print("Успешное подключение к базе данных")  # Принтуем, если успешно подключились
            return True
        except psycopg.Error as e:
            print(f"Ошибка подключения {e}")
            return False

    def disconnect(self):
        """Функция отключения от БД"""
        if self.conn:
            self.conn.close()

    def show_menu(self):
        """Меню для пользователя с вариантами выбора"""
        print("\nМеню Pokemons Battle")
        print("1. Получить информацию о тренере по ID")
        print("2. Вывести всех активных покемонов в базе данных")
        print("3. Показать топ 10 самых сильных покемонов")
        print("4. Подготовка к битве. Введите ID тренеров для проведения битвы")
        print("5. Проведение битвы")
        print("6. Проверка БД на запись о проведенной битве")
        print("0. Выход")

    def run(self):
        """Бесконечный цикл с выбором функций, через меню"""
        if not self.connect():
            return

        menu_actions = {
            "1": self.show_trainer_info,
            "2": self.show_all_active_pokemons,
            "3": self.show_top_pokemons_for_battle,
            "4": self.get_strongest_pokemon_for_battle,
            "5": self.conduct_battle,
            "6": self.check_battle_saved
        }

        try:
            while True:
                self.show_menu()
                choise = input("Выберите действие: ").strip()

                if choise == "0":  # Разрыв цикла
                    print("Выход из системы")
                    break

                action = menu_actions.get(choise)
                if action:
                    action()
                else:
                    print("Неверный ввод. Нормально введи")

        except KeyboardInterrupt:
            print("\nЗавершение работы")

        finally:  # В независимости от результатов в конце разрываем соединение с БД
            self.disconnect()

    """Функции для кнопочек"""

    def show_trainer_info(self):
        """
        Кнопка 1. Получает информацию о тренере по ID
        Запрашивает ID тренера и выводит его имя, уровень, город и количество активных покемонов
        """
        try:
            trainer_id = int(input("Введите ID тренера: "))  # Вводим ID числом
        except ValueError:
            print("Ошибка: ID должен быть числом!")  # Если не число - ожидаем ошибку
            return

        with self.conn.cursor() as cursor:  # Запрос в БД с помещением ответа в переменную
            cursor.execute("""
                SELECT 
                    t.id, 
                    t.name, 
                    t.level, 
                    t.city,
                    COUNT(p.id) FILTER (WHERE p.status = 1) as active_pokemons
                FROM trainers t
                LEFT JOIN pokemons p ON t.id = p.trainer_id
                WHERE t.id = %s
                GROUP BY t.id, t.name, t.level, t.city
            """, (trainer_id,))

            result = cursor.fetchone()

        if result:
            print(f"\nИнформация о тренере ID {trainer_id}:")
            print(f"   Имя: {result['name']}")
            print(f"   Уровень: {result['level']}")
            print(f"   Город: {result['city']}")
            print(f"   Активных покемонов: {result['active_pokemons']}")
        else:
            print(f"Тренер с ID {trainer_id} не найден!")

    def show_all_active_pokemons(self):
        """
        Кнопка 2. Показывает список всех активных покемонов в БД
        Выводит таблицу с ID покемона, именем, атакой, ID тренера и именем тренера
        Изначально планировалось брать ID отсюда, но вывод слишком большой и целях удобства сделана функция show_top_pokemons_for_battle
        """
        print("\n=== СПИСОК ПОКЕМОНОВ ДЛЯ БИТВЫ ===\n")

        with self.conn.cursor() as cursor:  # Запрос активных покемонов и их тренеров из БД
            cursor.execute("""
                SELECT 
                    p.id as pokemon_id,
                    p.name as pokemon_name,
                    p.attack,
                    t.id as trainer_id,
                    t.name as trainer_name
                FROM pokemons p
                JOIN trainers t ON p.trainer_id = t.id
                WHERE p.status = 1
                ORDER BY p.attack DESC, p.name
            """)

            pokemons = cursor.fetchall()

        if not pokemons:  # Если активных покемонов нет в БД
            print("Нет активных покемонов!")
            return

        # Подготавливаем данные для таблицы
        table_data = []
        for p in pokemons:
            table_data.append([
                p['pokemon_id'],
                p['pokemon_name'],
                p['attack'],
                p['trainer_id'],
                p['trainer_name']
            ])

        # Заголовки таблицы
        headers = ["ID покемона", "Имя", "Атака", "ID тренера", "Тренер"]

        # Выводим таблицу
        print(tabulate.tabulate(table_data, headers=headers, tablefmt="simple"))
        print(f"\nВсего активных покемонов: {len(pokemons)}")

    def show_top_pokemons_for_battle(self, limit=10):
        """
        Кнопка 3. Показывает топ самых сильных активных покемонов в БД
        Можно удобно(относительно) брать ID тренеров отсюда
        """
        print(f"\n=== ТОП-{limit} СИЛЬНЕЙШИХ ПОКЕМОНОВ ===\n")

        with self.conn.cursor() as cursor:  # Запрос в БД на покемонов с самой большой атакой
            cursor.execute("""
                SELECT 
                    p.id as pokemon_id,
                    p.name as pokemon_name,
                    p.attack,
                    p.win_count,
                    t.id as trainer_id,
                    t.name as trainer_name
                FROM pokemons p
                JOIN trainers t ON p.trainer_id = t.id
                WHERE p.status = 1
                ORDER BY p.attack DESC
                LIMIT %s
            """, (limit,))

            pokemons = cursor.fetchall()

        if not pokemons:
            print("Нет активных покемонов!")
            return

        # Подготавливаем данные для таблицы
        table_data = []
        for i, p in enumerate(pokemons, 1):
            table_data.append([
                i,
                p['pokemon_id'],
                p['pokemon_name'],
                p['attack'],
                p['win_count'],
                p['trainer_id'],
                p['trainer_name']
            ])

        # Заголовки
        headers = ["№", "ID покемона", "Имя покемона", "Атака", "Побед", "ID тренера", "Тренер"]

        # Выводим таблицу
        print(tabulate.tabulate(table_data, headers=headers, tablefmt="simple"))

    def get_strongest_pokemon_for_battle(self):
        """
        Кнопка 4. Запрашивает ID двух тренеров и находит их сильнейших покемонов
        """
        print("\n=== ПОДГОТОВКА К БИТВЕ ===\n")

        # Запрашиваем ID тренеров
        try:
            self.trainer1_id = int(input("Введите ID первого тренера: "))
            self.trainer2_id = int(input("Введите ID второго тренера: "))
        except ValueError:
            print("Ошибка: ID должны быть числами!")
            return

        # Функция для поиска сильнейшего покемона одного тренера
        def find_strongest(trainer_id):
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        p.id,
                        p.name,
                        p.attack,
                        p.win_count,
                        t.name as trainer_name
                    FROM pokemons p
                    JOIN trainers t ON p.trainer_id = t.id
                    WHERE p.trainer_id = %s AND p.status = 1
                    ORDER BY p.attack DESC, p.win_count DESC
                    LIMIT 1
                """, (trainer_id,))
                return cursor.fetchone()

        # Ищем покемонов
        self.pokemon1 = find_strongest(self.trainer1_id)
        self.pokemon2 = find_strongest(self.trainer2_id)

        # Проверяем, что покемоны найдены
        if not self.pokemon1:
            print(f"У тренера с ID {self.trainer1_id} нет активных покемонов!")
            return

        if not self.pokemon2:
            print(f"У тренера с ID {self.trainer2_id} нет активных покемонов!")
            return

            # Выводим информацию о найденных покемонах
        print("\nНайдены сильнейшие покемоны:")
        print(f"\n1. Имя тренера: {self.pokemon1['trainer_name']} (ID тренера: {self.trainer1_id})")
        print(f"   Сильнейший покемон: {self.pokemon1['name']} (ID: {self.pokemon1['id']})")
        print(f"   Атака: {self.pokemon1['attack']}, Побед: {self.pokemon1['win_count']}")

        print(f"\n2. Имя тренера: {self.pokemon2['trainer_name']} (ID тренера: {self.trainer2_id})")
        print(f"   Сильнейший покемон: {self.pokemon2['name']} (ID: {self.pokemon2['id']})")
        print(f"   Атака: {self.pokemon2['attack']}, Побед: {self.pokemon2['win_count']}")

    def conduct_battle(self):
        """
        Кнопка 5. Проведение битвы.
        Конструктор битвы, последовательно вызывает:
        - simulate_battle - для определения победителя
        - save_battle_result - для сохранения результата в БД
        - print_battle_result - для вывода результата на экран
        """
        if not self.pokemon1 or not self.pokemon2:  # Проверяем, что тренеры выбраны в пункте 4
            print("Сначала подготовьте битву, выбрав тренеров в опции 4.")
            return

        print("\n=== ПРОВЕДЕНИЕ БИТВЫ ===\n")

        # Определяем победителя и проигравшего
        winner, loser = self.simulate_battle(self.pokemon1, self.pokemon2)

        # Сохраняем результат в БД
        self.save_battle_result(self.trainer1_id, self.trainer2_id, self.pokemon1, self.pokemon2, winner, loser)

        # Выводим результат на экран
        self.print_battle_result(winner, loser)

    def simulate_battle(self, pokemon1, pokemon2):
        """Симуляция битвы между двумя покемонами"""
        if pokemon1['attack'] > pokemon2['attack']:
            return pokemon1, pokemon2
        elif pokemon2['attack'] > pokemon1['attack']:
            return pokemon2, pokemon1
        else:
            if random.random() < 0.5:  # При равной атаке - случайный выбор
                return pokemon1, pokemon2
            else:
                return pokemon2, pokemon1

    def save_battle_result(self, trainer1_id, trainer2_id, pokemon1, pokemon2, winner, loser):
        """Сохраняет результат битвы в базу данных"""
        try:
            cur = self.conn.cursor()
            now = datetime.now()  # текущее время для записи битвы

            # Определяем ID тренера-победителя и проигравшего
            if winner['id'] == pokemon1['id']:
                trainer_winner_id = trainer1_id
                trainer_loser_id = trainer2_id
            else:
                trainer_winner_id = trainer2_id
                trainer_loser_id = trainer1_id

            winner_id = winner['id']
            loser_id = loser['id']
            attacking_pok_id = pokemon1['id']  # Первый - атакующий

            # Вставляем данные о битве в таблицу battles
            cur.execute("""
                INSERT INTO battles 
                (date, trainer_winner_id, trainer_loser_id, winner, loser, attacking_pok_id, loser_attack, winner_attack)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                now,
                trainer_winner_id,
                trainer_loser_id,
                winner_id,
                loser_id,
                attacking_pok_id,
                loser['attack'],  # атака проигравшего
                winner['attack']  # победителя
            ))

            # Обновляем счетчик побед у покемона-победителя
            cur.execute("""
                UPDATE pokemons SET win_count = win_count + 1 WHERE id = %s
            """, (winner_id,))

            # Деактивируем проигравшего покемона (status = 0)
            cur.execute("""
                UPDATE pokemons SET status = 0 WHERE id = %s
            """, (loser_id,))

            # Подтверждаем все изменения в БД
            self.conn.commit()
            print("Результат битвы сохранен в БД")

            # Обновляем win_count в памяти
            if winner['id'] == pokemon1['id']:
                self.pokemon1['win_count'] += 1
            else:
                self.pokemon2['win_count'] += 1

        # В случае ошибки отменяем транзакцию
        except psycopg.Error as e:
            self.conn.rollback()
            print(f"Ошибка сохранения: {e}")

    def print_battle_result(self, winner, loser):
        """Показываем результаты битвы"""
        print("\n=== РЕЗУЛЬТАТ БИТВЫ ===\n")
        print(f"Победитель: {winner['name']} (тренер: {winner['trainer_name']}, атака: {winner['attack']})")
        print(f"Проигравший: {loser['name']} (тренер: {loser['trainer_name']}, атака: {loser['attack']})")

    def check_battle_saved(self):
        """
        Кнопка 6. Проверяет, сохранились ли данные о битве в БД (показывает 5 последних битв из таблицы battle)
        """
        with self.conn.cursor() as cursor:
            # Проверяем последние 5 битв (сортировка по убыванию ID)
            cursor.execute("""
                SELECT id, date, winner, loser, winner_attack 
                FROM battles 
                ORDER BY id DESC 
                LIMIT 5
            """)
            battles = cursor.fetchall()

            if battles:
                print("\n=== ПОСЛЕДНИЕ БИТВЫ В БД ===")
                for b in battles:
                    print(
                        f"ID: {b['id']}, Дата: {b['date']}, Победитель: {b['winner']}, Проигравший: {b['loser']}, Атака: {b['winner_attack']}")
            else:
                print("В таблице battles нет записей!")


if __name__ == '__main__':
    """Точка входа в программу"""

    # Параметры подключения к БД
    conn_params = {
        "dbname": "pokemonbattle_db",
        "host": "localhost",
        "port": 5432,
        "user": 'pokemonbattle_user',
        "password": "123456"
    }

    app = BattlePanel(conn_params)
    app.run()
