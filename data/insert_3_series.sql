TRUNCATE TABLE series RESTART IDENTITY;

INSERT INTO series (name, photo, rating, status, review)
VALUES
(
    'Name1 from sql3',
    'https://avatars.mds.yandex.net/get-kinopoisk-image/1773646/21324634-7afd-4443-8ac4-5c4097ac5b6c/600x900',
    8,
    'watched',
    'Отличный сериал!'
),
(
    'Name2 from sql3',
    'https://avatars.mds.yandex.net/get-kinopoisk-image/1773646/21324634-7afd-4443-8ac4-5c4097ac5b6c/600x900',
    9,
    'watching',
    'Интересный сюжет'
),
(
    'Name3 from sql3',
    'https://avatars.mds.yandex.net/get-kinopoisk-image/1773646/21324634-7afd-4443-8ac4-5c4097ac5b6c/600x900',
    10,
    'will_watch',
    'Ожидаю с нетерпением'
);