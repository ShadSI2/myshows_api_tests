TRUNCATE TABLE series RESTART IDENTITY;

INSERT INTO series (name, photo, rating, status, review)
VALUES (
    'Name from sql1',
    'https://avatars.mds.yandex.net/get-kinopoisk-image/1773646/21324634-7afd-4443-8ac4-5c4097ac5b6c/600x900',
    8,
    'watched',
    'Отличный сериал!'
);