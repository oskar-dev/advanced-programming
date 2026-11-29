import json

from fastapi import FastAPI, HTTPException, Body, status

from typing import List, Optional
from sqlalchemy import Float, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import Session
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Movie(Base):
    __tablename__ = "movies"

    movie_id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    genres: Mapped[str] = mapped_column(String(255))

    def __init__(self, id: int, title: str, genres: list):
        self.movie_id = id
        self.title = title
        self.genres = "|".join(genres)

    def to_dict(self):
        return {
            "id": self.movie_id,
            "title": self.title,
            "genres": self.genres
        }

class Link(Base):
    __tablename__ = "links"

    link_id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.movie_id"))
    imdb_id: Mapped[Optional[int]] = mapped_column(Integer)
    tmdb_id: Mapped[Optional[int]] = mapped_column(Integer)

    def __init__(self, movie_id: int, imdb_id: int, tmdb_id: int):
        self.movie_id = movie_id
        self.imdb_id = imdb_id
        self.tmdb_id = tmdb_id

    def to_dict(self):
        return {
            "movie_id": self.movie_id,
            "imdb_id": self.imdb_id,
            "tmdb_id": self.tmdb_id
        }

class Rating(Base):
    __tablename__ = "ratings"

    rating_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.movie_id"))
    rating: Mapped[float] = mapped_column(Float)
    timestamp: Mapped[int] = mapped_column(Integer)

    def __init__(self, user_id: int, movie_id: int, rating: float, timestamp: int):
        self.user_id = user_id
        self.movie_id = movie_id
        self.rating = rating
        self.timestamp = timestamp

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "movie_id": self.movie_id,
            "rating": self.rating,
            "timestamp": self.timestamp
        }

class Tag(Base):
    __tablename__ = "tags"

    tag_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.movie_id"))
    tag: Mapped[str] = mapped_column(String(255))
    timestamp: Mapped[int] = mapped_column(Integer)

    def __init__(self, user_id: int, movie_id: int, tag: str, timestamp: int):
        self.user_id = user_id
        self.movie_id = movie_id
        self.tag = tag
        self.timestamp = timestamp

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "movie_id": self.movie_id,
            "tag": self.tag,
            "timestamp": self.timestamp
        }

engine = create_engine("sqlite:///movies.db", echo=True)

Base.metadata.create_all(engine)

#  IMPORT DATA FROM CSV FILES INTO DATABASE
# with Session(engine) as session:

#     for movie in data.load_movies():
#         session.add(Movie(movie.movie_id, movie.title, movie.genres))

#     for link in data.load_links():
#         session.add(Link(link.movie_id, link.imdb_id, link.tmdb_id))

#     for rating in data.load_ratings():
#         session.add(Rating(rating.user_id, rating.movie_id, rating.rating, rating.timestamp))

#     for tag in data.load_tags():
#         session.add(Tag(tag.user_id, tag.movie_id, tag.tag, tag.timestamp))

#     session.commit()

app = FastAPI()

@app.get("/helloworld")
def get_hello_world():
    return {"Hello": "world"}

# REGION MOVIES

@app.get("/movies")
def get_movies():
    with Session(engine) as session:
        movies = session.query(Movie).all()
        return [movie.to_dict() for movie in movies]

@app.get("/movies/{id}")
def get_movie(id: int):
    with Session(engine) as session:
        movie = session.query(Movie).get(id)

        if(movie is None):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        return movie

@app.post("/movies", status_code = status.HTTP_201_CREATED)
def post_movie(body = Body()):
    with Session(engine) as session:
        movie = Movie(None, body['title'], body['genres'])

        session.add(movie)
        session.commit()

        return movie.to_dict()

@app.put("/movies/{id}")
def put_movie(id: int, body = Body()):
    with Session(engine) as session:
        movie = session.query(Movie).get(id)

        if movie is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        movie.title = body['title']
        movie.genres = body['genres']
        session.commit()
        session.refresh(movie)
        return movie.to_dict()

@app.delete("/movies/{id}")
def delete_movie(id: int):
    with Session(engine) as session:
        movie = session.query(Movie).get(id)

        if movie is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        session.delete(movie)
        session.commit()
        return movie.to_dict()

# END REGION MOVIES

# REGION LINKS

@app.get("/links")
def get_links():
    with Session(engine) as session:
        links = session.query(Link).all()
        return [link.to_dict() for link in links]

@app.get("/links/{id}")
def get_links(id: int):
    with Session(engine) as session:
        link = session.query(Link).get(id)

        if link is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        return link

@app.post("/links", status_code = status.HTTP_201_CREATED)
def post_links(body = Body()):
    with Session(engine) as session:
        link = Link(body['movie_id'], body['imdb_id'], body['tmdb_id'])
        session.add(link)
        session.commit()
        session.refresh(link)
        return link.to_dict()

@app.put("/links/{id}")
def put_links(id: int, body = Body()):
    with Session(engine) as session:
        link = session.query(Link).get(id)

        if link is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        link.movie_id = body['movie_id']
        link.imdb_id = body['imdb_id']
        link.tmdb_id = body['tmdb_id']
        session.commit()
        session.refresh(link)
        return link.to_dict()

@app.delete("/links/{id}")
def delete_links(id: int):
    with Session(engine) as session:
        link = session.query(Link).get(id)

        if link is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        session.delete(link)
        session.commit()
        return link.to_dict()

# END REGION LINKS

# REGION RATIGS

@app.get("/ratings")
def get_ratings():
    with Session(engine) as session:
        ratings = session.query(Rating).all()
        return [rating.to_dict() for rating in ratings]

@app.get("/ratings/{id}")
def get_ratings(id: int):
    with Session(engine) as session:
        rating = session.query(Rating).get(id)

        if rating is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        return rating

@app.post("/ratings", status_code = status.HTTP_201_CREATED)
def post_ratings(body = Body()):
    with Session(engine) as session:
        rating = Rating(body['user_id'], body['movie_id'], body['rating'], body['timestamp'])
        session.add(rating)
        session.commit()
        session.refresh(rating)
        return rating.to_dict()

@app.put("/ratings/{id}")
def put_ratings(id: int, body = Body()):
    with Session(engine) as session:
        rating = session.query(Rating).get(id)

        if rating is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        rating.user_id = body['user_id']
        rating.movie_id = body['movie_id']
        rating.rating = body['rating']
        rating.timestamp = body['timestamp']
        session.commit()
        session.refresh(rating)
        return rating.to_dict()

@app.delete("/ratings/{id}")
def delete_ratings(id: int):
    with Session(engine) as session:
        rating = session.query(Rating).get(id)

        if rating is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        session.delete(rating)
        session.commit()
        return rating.to_dict()

# END REGION RATINGS

# REGION TAGS

@app.get("/tags")
def get_tags():
    with Session(engine) as session:
        tags = session.query(Tag).all()
        return [tag.to_dict() for tag in tags]

@app.get("/tags/{id}")
def get_tags(id: int):
    with Session(engine) as session:
        tag = session.query(Tag).get(id)

        if tag is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        return tag

@app.post("/tags", status_code = status.HTTP_201_CREATED)
def post_tags(body = Body()):
    with Session(engine) as session:
        tag = Tag(body['user_id'], body['movie_id'], body['tag'], body['timestamp'])
        session.add(tag)
        session.commit()
        session.refresh(tag)
        return tag.to_dict()

@app.put("/tags/{id}")
def put_tags(id: int, body = Body()):
    with Session(engine) as session:
        tag = session.query(Tag).get(id)

        if tag is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        tag.user_id = body['user_id']
        tag.movie_id = body['movie_id']
        tag.tag = body['tag']
        tag.timestamp = body['timestamp']
        session.commit()
        session.refresh(tag)
        return tag.to_dict()

@app.delete("/tags/{id}")
def delete_tags(id: int):
    with Session(engine) as session:
        tag = session.query(Tag).get(id)

        if tag is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found"
            )

        session.delete(tag)
        session.commit()
        return tag.to_dict()

#END REGION TAGS