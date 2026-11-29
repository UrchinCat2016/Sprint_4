import pytest


BOOKS = {
    'Дюна': 'Фантастика',
    'Хоббит': 'Фантастика',
    'Оно': 'Ужасы',
    'Шерлок Холмс': 'Детективы',
    'Винни-Пух': 'Мультфильмы',
    'Смешные рассказы': 'Комедии',
    'Без жанра': '',
}


def test_init_creates_empty_collection_and_expected_genres(collector):
    assert collector.books_genre == {}
    assert collector.favorites == []
    assert collector.genre == [
        'Фантастика', 'Ужасы', 'Детективы', 'Мультфильмы', 'Комедии'
    ]
    assert collector.genre_age_rating == ['Ужасы', 'Детективы']


@pytest.mark.parametrize(
    'name, initial_books, expected_books',
    [
        ('', {}, {}),
        ('А', {}, {'А': ''}),
        ('А' * 40, {}, {'А' * 40: ''}),
        ('А' * 41, {}, {}),
        ('Дюна', {'Дюна': ''}, {'Дюна': ''}),
        ('Дюна', {'Дюна': 'Фантастика'}, {'Дюна': 'Фантастика'}),
    ],
    ids=['empty', 'one-char', '40-chars', '41-chars',
         'duplicate-no-genre', 'duplicate-with-genre'],
)
def test_add_new_book_checks_name_length_and_duplicates(
    collector, name, initial_books, expected_books
):
    collector.books_genre = initial_books.copy()

    collector.add_new_book(name)

    assert collector.books_genre == expected_books


@pytest.mark.parametrize(
    'name, genre, expected_genre',
    [
        ('Дюна', 'Фантастика', 'Фантастика'),
        ('Дюна', 'Ужасы', 'Ужасы'),
        ('Дюна', 'Детективы', 'Детективы'),
        ('Дюна', 'Мультфильмы', 'Мультфильмы'),
        ('Дюна', 'Комедии', 'Комедии'),
        ('Дюна', 'Роман', 'Комедии'),
        ('Дюна', '', 'Комедии'),
        ('Нет такой книги', 'Ужасы', 'Комедии'),
    ],
    ids=['fantasy', 'horror', 'detective', 'cartoon', 'comedy',
         'unknown-genre', 'empty-genre', 'unknown-book'],
)
def test_set_book_genre_updates_only_existing_book_with_allowed_genre(
    collector, name, genre, expected_genre
):
    collector.books_genre = {'Дюна': 'Комедии'}

    collector.set_book_genre(name, genre)

    assert collector.books_genre == {'Дюна': expected_genre}


@pytest.mark.parametrize(
    'name, expected_genre',
    [('Дюна', 'Фантастика'), ('Без жанра', ''), ('Нет такой книги', None)],
    ids=['assigned', 'unassigned', 'unknown-book'],
)
def test_get_book_genre_returns_genre_or_none(
    collector, name, expected_genre
):
    collector.books_genre = BOOKS.copy()

    assert collector.get_book_genre(name) == expected_genre


@pytest.mark.parametrize(
    'books, genre, expected_books',
    [
        (BOOKS, 'Фантастика', ['Дюна', 'Хоббит']),
        (BOOKS, 'Ужасы', ['Оно']),
        (BOOKS, 'Детективы', ['Шерлок Холмс']),
        (BOOKS, 'Мультфильмы', ['Винни-Пух']),
        (BOOKS, 'Комедии', ['Смешные рассказы']),
        (BOOKS, 'Роман', []),
        (BOOKS, '', []),
        ({}, 'Фантастика', []),
        ({'Оно': 'Ужасы'}, 'Фантастика', []),
    ],
    ids=['fantasy', 'horror', 'detective', 'cartoon', 'comedy',
         'unknown-genre', 'empty-genre', 'empty-collection', 'no-matches'],
)
def test_get_books_with_specific_genre_returns_only_matching_books(
    collector, books, genre, expected_books
):
    collector.books_genre = books.copy()

    assert sorted(collector.get_books_with_specific_genre(genre)) == sorted(
        expected_books
    )


@pytest.mark.parametrize(
    'books', [{}, {'Без жанра': ''}, BOOKS],
    ids=['empty', 'unassigned', 'populated'],
)
def test_get_books_genre_returns_current_dictionary(collector, books):
    collector.books_genre = books.copy()

    assert collector.get_books_genre() == books


@pytest.mark.parametrize(
    'books, expected_books',
    [
        ({}, []),
        (BOOKS, ['Дюна', 'Хоббит', 'Винни-Пух', 'Смешные рассказы']),
        ({'Оно': 'Ужасы', 'Шерлок Холмс': 'Детективы'}, []),
        ({'Без жанра': ''}, []),
    ],
    ids=['empty', 'mixed-genres', 'age-restricted-only', 'unassigned-only'],
)
def test_get_books_for_children_excludes_age_restricted_and_unassigned(
    collector, books, expected_books
):
    collector.books_genre = books.copy()

    assert sorted(collector.get_books_for_children()) == sorted(expected_books)


@pytest.mark.parametrize(
    'initial_favorites, name, expected_favorites',
    [
        ([], 'Дюна', ['Дюна']),
        (['Дюна'], 'Хоббит', ['Дюна', 'Хоббит']),
        (['Дюна'], 'Дюна', ['Дюна']),
        (['Дюна'], 'Нет такой книги', ['Дюна']),
    ],
    ids=['first-book', 'second-book', 'duplicate', 'unknown-book'],
)
def test_add_book_in_favorites_adds_existing_book_only_once(
    collector, initial_favorites, name, expected_favorites
):
    collector.books_genre = BOOKS.copy()
    collector.favorites = initial_favorites.copy()

    collector.add_book_in_favorites(name)

    assert sorted(collector.favorites) == sorted(expected_favorites)


@pytest.mark.parametrize(
    'initial_favorites, name, expected_favorites',
    [
        ([], 'Дюна', []),
        (['Дюна'], 'Дюна', []),
        (['Дюна', 'Хоббит'], 'Дюна', ['Хоббит']),
        (['Дюна'], 'Нет такой книги', ['Дюна']),
    ],
    ids=['empty', 'last-favorite', 'one-of-two', 'not-in-favorites'],
)
def test_delete_book_from_favorites_removes_only_requested_book(
    collector, initial_favorites, name, expected_favorites
):
    collector.books_genre = BOOKS.copy()
    collector.favorites = initial_favorites.copy()

    collector.delete_book_from_favorites(name)

    assert sorted(collector.favorites) == sorted(expected_favorites)


@pytest.mark.parametrize(
    'favorites', [[], ['Дюна'], ['Дюна', 'Хоббит']],
    ids=['empty', 'one-book', 'two-books'],
)
def test_get_list_of_favorites_books_returns_current_favorites(
    collector, favorites
):
    collector.books_genre = BOOKS.copy()
    collector.favorites = favorites.copy()

    assert collector.get_list_of_favorites_books() == favorites
