from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from .. import models, schema
from ..database import get_db

router = APIRouter(tags=["Browse"])


@router.get("/all_theaters", response_model=list[schema.TheaterOut])
def all_theaters(db: Session = Depends(get_db),
                 city: Optional[str] = None,
                 rating: Optional[float] = None,
                 capacity: Optional[int] = None,
                 limit: int = Query(20, le=100),
                 skip: int = 0):
    query = db.query(models.Theater)
    if city:
        query = query.filter(models.Theater.city.ilike(city))
    if rating is not None:
        query = query.filter(models.Theater.rating >= rating)
    if capacity is not None:
        query = query.filter(models.Theater.capacity >= capacity)
    return query.offset(skip).limit(limit).all()


@router.get("/movies", response_model=list[schema.MovieOut])
def all_movies(db: Session = Depends(get_db),
               language: Optional[str] = None,
               genre: Optional[str] = None,
               limit: int = Query(20, le=100),
               skip: int = 0):
    query = db.query(models.Movie)
    if language:
        query = query.filter(models.Movie.movie_language.ilike(language))
    if genre:
        query = query.filter(models.Movie.movie_genre.ilike(genre))
    return query.offset(skip).limit(limit).all()


@router.get("/shows", response_model=list[schema.ShowOut])
def all_shows(db: Session = Depends(get_db),
              movie_id: Optional[int] = None,
              city: Optional[str] = None,
              on_date: Optional[date] = None,
              limit: int = Query(20, le=100),
              skip: int = 0):
    query = db.query(models.Show)
    if movie_id is not None:
        query = query.filter(models.Show.movie_id == movie_id)
    if city:
        query = (query.join(models.Theater, models.Theater.theater_id == models.Show.theater_id)
                      .filter(models.Theater.city.ilike(city)))
    if on_date is not None:
        query = query.filter(func.date(models.Show.show_time) == on_date)
    return query.order_by(models.Show.show_time).offset(skip).limit(limit).all()


@router.get("/shows/{show_id}/seats")
def seat_map(show_id: int, db: Session = Depends(get_db)):
    show = db.query(models.Show).filter(models.Show.show_id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")

    seats = (db.query(models.Seat)
               .filter(models.Seat.theater_id == show.theater_id)
               .order_by(models.Seat.seat_no).all())
    booked = {row[0] for row in
              db.query(models.Booking.seat_id).filter(models.Booking.show_id == show_id).all()}

    return {
        "show_id": show_id,
        "total": len(seats),
        "booked": len(booked),
        "available": len(seats) - len(booked),
        "seats": [{"seat_id": s.seat_id, "seat_no": s.seat_no,
                   "status": "booked" if s.seat_id in booked else "available"}
                  for s in seats],
    }