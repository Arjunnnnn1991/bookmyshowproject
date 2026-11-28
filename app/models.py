from sqlalchemy import (
    Column, Integer, String, Float, TIMESTAMP, ForeignKey,
    Date, DateTime, UniqueConstraint, func,
)
from sqlalchemy.orm import relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    designation = Column(String, nullable=False, default="user")
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=func.now())


class Movie(Base):
    __tablename__ = "movies"

    movie_id = Column(Integer, primary_key=True, nullable=False)
    movie_name = Column(String, nullable=False)
    movie_language = Column(String, nullable=True, default="Hindi")
    movie_duration = Column(Integer, nullable=False)          # minutes
    movie_genre = Column(String, nullable=True)
    release_date = Column(Date, nullable=False)


class Theater(Base):
    __tablename__ = "theaters"

    theater_id = Column(Integer, primary_key=True, nullable=False)
    listed_by = Column(String, nullable=False)
    city = Column(String, nullable=False, index=True)
    rating = Column(Float, nullable=False)
    capacity = Column(Integer, nullable=True, default=350)


class Show(Base):
    __tablename__ = "shows"

    show_id = Column(Integer, primary_key=True, nullable=False)
    movie_id = Column(Integer, ForeignKey("movies.movie_id", ondelete="CASCADE"), nullable=False)
    theater_id = Column(Integer, ForeignKey("theaters.theater_id", ondelete="CASCADE"), nullable=False)
    show_time = Column(DateTime, nullable=False)
    price = Column(Integer, nullable=False)

    movie = relationship("Movie")
    theater = relationship("Theater")


class Seat(Base):
    __tablename__ = "seats"

    seat_id = Column(Integer, primary_key=True, nullable=False)
    seat_no = Column(Integer, nullable=False)
    theater_id = Column(Integer, ForeignKey("theaters.theater_id", ondelete="CASCADE"), nullable=False)

    theater = relationship("Theater")

    __table_args__ = (
        UniqueConstraint("theater_id", "seat_no", name="uq_theater_seat"),
    )


class Booking(Base):
    __tablename__ = "bookings"

    booking_id = Column(Integer, primary_key=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    show_id = Column(Integer, ForeignKey("shows.show_id", ondelete="CASCADE"), nullable=False)
    seat_id = Column(Integer, ForeignKey("seats.seat_id", ondelete="CASCADE"), nullable=False)

    show = relationship("Show")
    seat = relationship("Seat")
    user = relationship("User")

    __table_args__ = (
        UniqueConstraint("show_id", "seat_id", name="uq_show_seat"),
    )