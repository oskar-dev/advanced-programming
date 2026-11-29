import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import main


@pytest.fixture
def test_engine(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}"
    )
    main.Base.metadata.drop_all(engine)
    main.Base.metadata.create_all(engine)
    yield engine
    main.Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(test_engine, monkeypatch):
    monkeypatch.setattr(main, "engine", test_engine)
    return TestClient(main.app)


@pytest.fixture
def create_data_set(test_engine):
    with Session(test_engine) as session:
        movie = main.Movie(1, "Seed Movie", ["Drama"])
        session.add(movie)
        session.flush()
        session.add(main.Link(1, 123, 456))
        session.add(main.Rating(1, 1, 4.5, 10231231))
        session.add(main.Tag(1, 1, "seed tag", 10231231))
        session.commit()


def test_hello_world(client):
    response = client.get("/helloworld")

    assert response.status_code == 200
    assert response.json() == {"Hello": "world"}


@pytest.mark.parametrize(
    ("path", "payload", "expected"),
    [
        (
            "/movies",
            {"title": "Test Movie", "genres": ["Action", "Comedy"]},
            {"title": "Test Movie", "genres": "Action|Comedy"},
        ),
        (
            "/links",
            {"movie_id": 1, "imdb_id": 1001, "tmdb_id": 2001},
            {"movie_id": 1, "imdb_id": 1001, "tmdb_id": 2001},
        ),
        (
            "/ratings",
            {"user_id": 7, "movie_id": 1, "rating": 4.0, "timestamp": 123456},
            {"user_id": 7, "movie_id": 1, "rating": 4.0, "timestamp": 123456},
        ),
        (
            "/tags",
            {"user_id": 7, "movie_id": 1, "tag": "new tag", "timestamp": 123456},
            {"user_id": 7, "movie_id": 1, "tag": "new tag", "timestamp": 123456},
        ),
    ],
)
def test_create_endpoints(client, path, payload, expected):
    if path == "/movies":
        response = client.post(path, json=payload)
        assert response.status_code == 201
        body = response.json()
        assert body["title"] == expected["title"]
        assert body["genres"] == expected["genres"]
        assert isinstance(body["id"], int)
    else:
        response = client.post(path, json=payload)
        assert response.status_code == 201
        assert {key: response.json()[key] for key in expected} == expected


def test_list_and_get_endpoints(client, create_data_set):
    for path in ("/movies", "/links", "/ratings", "/tags"):
        response = client.get(path)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
        assert response.json()

    for path in ("/movies/1", "/links/1", "/ratings/1", "/tags/1"):
        response = client.get(path)
        assert response.status_code == 200


def test_update_endpoints(client, create_data_set):
    movie = client.put(
        "/movies/1",
        json={"title": "Updated Movie", "genres": "Sci-Fi"},
    )
    link = client.put(
        "/links/1",
        json={"movie_id": 1, "imdb_id": 999, "tmdb_id": 888},
    )
    rating = client.put(
        "/ratings/1",
        json={"user_id": 2, "movie_id": 1, "rating": 5.0, "timestamp": 654321},
    )
    tag = client.put(
        "/tags/1",
        json={"user_id": 2, "movie_id": 1, "tag": "updated tag", "timestamp": 654321},
    )

    assert movie.status_code == 200
    assert movie.json()["title"] == "Updated Movie"
    assert movie.json()["genres"] == "Sci-Fi"
    assert link.status_code == 200
    assert link.json()["imdb_id"] == 999
    assert rating.status_code == 200
    assert rating.json()["rating"] == 5.0
    assert tag.status_code == 200
    assert tag.json()["tag"] == "updated tag"


def test_delete_endpoints(client, create_data_set):
    for path in (
        "/movies/1",
        "/links/1",
        "/ratings/1",
        "/tags/1",
    ):
        response = client.delete(path)
        assert response.status_code == 200
        assert response.json()


@pytest.mark.parametrize(
    "path",
    [
        "/movies/999",
        "/links/999",
        "/ratings/999",
        "/tags/999",
    ],
)
def test_get_missing_resource_returns_404(client, path):
    response = client.get(path)

    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}


@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("put", "/movies/999", {"title": "Missing", "genres": ["Drama"]}),
        ("put", "/links/999", {"movie_id": 1, "imdb_id": 1, "tmdb_id": 1}),
        (
            "put",
            "/ratings/999",
            {"user_id": 1, "movie_id": 1, "rating": 1.0, "timestamp": 1},
        ),
        (
            "put",
            "/tags/999",
            {"user_id": 1, "movie_id": 1, "tag": "missing", "timestamp": 1},
        ),
        ("delete", "/movies/999", None),
        ("delete", "/links/999", None),
        ("delete", "/ratings/999", None),
        ("delete", "/tags/999", None),
    ],
)
def test_mutation_missing_resource_returns_404(client, method, path, payload):
    if payload is None:
        response = getattr(client, method)(path)
    else:
        response = getattr(client, method)(path, json=payload)

    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}
