from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, oauth2, schema
from ..database import get_db

router = APIRouter(tags=["Admin"], dependencies=[Depends(oauth2.require_admin)])


# ---------- Theaters ----------
@router.post("/list_theater", status_code=status.HTTP_201_CREATED,
             response_model=schema.TheaterOut)
def add_theater(details: schema.TheaterCreate, db: Session = Depends(get_db),
                admin: models.User = Depends(oauth2.require_admin)):
    theater = models.Theater(**details.model_dump())
    theater.listed_by = admin.email
    db.add(theater)
    db.commit()
    db.refresh(theater)
    return theater


@router.put("/theaters/{theater_id}", response_model=schema.TheaterOut)
def update_theater(theater_id: int, details: schema.TheaterCreate,
                   db: Session = Depends(get_db)):
    theater = db.query(models.Theater).filter(models.Theater.theater_id == theater_id).first()
    if not theater:
        raise HTTPException(status_code=404, detail="Theater not found")
    for field, value in details.model_dump().items():
        setattr(theater, field, value)
    db.commit()
    db.refresh(theater)
    return theater


@router.delete("/theaters/{theater_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_theater(theater_id: int, db: Session = Depends(get_db)):
    theater = db.query(models.Theater).filter(models.Theater.theater_id == theater_id).first()
    if not theater:
        raise HTTPException(status_code=404, detail="Theater not found")
    db.delete(theater)          # shows, seats and bookings go with it (ON DELETE CASCADE)
    db.commit()


@router.post("/theaters/{theater_id}/seats/generate", status_code=status.HTTP_201_CREATED)
def generate_seats(theater_id: int, db: Session = Depends(get_db)):
    """Creates seats 1..capacity for a theater, once."""
    theater = db.query(models.Theater).filter(models.Theater.theater_id == theater_id).first()
    if not theater:
        raise HTTPException(status_code=404, detail="Theater not found")

    already = db.query(models.Seat).filter(models.Seat.theater_id == theater_id).first()
    if already:
        raise HTTPException(status_code=409, detail="Seats already exist for this theater")

    total = theater.capacity or 350
    db.add_all([models.Seat(seat_no=n, theater_id=theater_id) for n in range(1, total + 1)])
    db.commit()
    return {"theater_id": theater_id, "seats_created": total}


# ---------- Movies ----------
@router.post("/movies", status_code=status.HTTP_201_CREATED, response_model=schema.MovieOut)
def add_movie(details: schema.MovieCreate, db: Session = Depends(get_db)):
    movie = models.Movie(**details.model_dump())
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


@router.delete("/movies/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(models.Movie).filter(models.Movie.movie_id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    db.delete(movie)
    db.commit()


# ---------- Shows ----------
@router.post("/shows", status_code=status.HTTP_201_CREATED, response_model=schema.ShowOut)
def add_show(details: schema.ShowCreate, db: Session = Depends(get_db)):
    movie = db.query(models.Movie).filter(models.Movie.movie_id == details.movie_id).first()
    theater = db.query(models.Theater).filter(models.Theater.theater_id == details.theater_id).first()
    if not movie or not theater:
        raise HTTPException(status_code=404, detail="Movie or theater not found")

    # reject a show that overlaps another show in the same theater
    new_start = details.show_time
    new_end = new_start + timedelta(minutes=movie.movie_duration)
    others = (db.query(models.Show, models.Movie)
                .join(models.Movie, models.Movie.movie_id == models.Show.movie_id)
                .filter(models.Show.theater_id == details.theater_id).all())
    for other, other_movie in others:
        other_end = other.show_time + timedelta(minutes=other_movie.movie_duration)
        if new_start < other_end and other.show_time < new_end:
            raise HTTPException(status_code=409,
                                detail="Another show overlaps this time in this theater")

    show = models.Show(**details.model_dump())
    db.add(show)
    db.commit()
    db.refresh(show)
    return show


@router.delete("/shows/{show_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_show(show_id: int, db: Session = Depends(get_db)):
    show = db.query(models.Show).filter(models.Show.show_id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    db.delete(show)
    db.commit()