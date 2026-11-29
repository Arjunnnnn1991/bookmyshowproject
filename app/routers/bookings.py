from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models, oauth2, schema
from ..database import get_db

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schema.BookingOut)
def create_booking(data: schema.BookingCreate,
                   db: Session = Depends(get_db),
                   current_user: models.User = Depends(oauth2.get_current_user)):
    show = db.query(models.Show).filter(models.Show.show_id == data.show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")

    if show.show_time <= datetime.now():
        raise HTTPException(status_code=400, detail="This show has already started")

    seat = db.query(models.Seat).filter(models.Seat.seat_id == data.seat_id).first()
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")

    # the seat must belong to the theater where this show runs
    if seat.theater_id != show.theater_id:
        raise HTTPException(status_code=400, detail="Seat does not belong to this show's theater")

    # friendly check for the normal case
    taken = (db.query(models.Booking)
               .filter(models.Booking.show_id == data.show_id,
                       models.Booking.seat_id == data.seat_id).first())
    if taken:
        raise HTTPException(status_code=409, detail="Seat already booked for this show")

    booking = models.Booking(user_id=current_user.user_id,
                             show_id=data.show_id,
                             seat_id=data.seat_id)
    try:
        db.add(booking)
        db.commit()
        db.refresh(booking)
    except IntegrityError:
        # two people clicked at the same moment: the unique constraint stops the second
        db.rollback()
        raise HTTPException(status_code=409, detail="Seat already booked for this show")

    return booking


@router.get("/me", response_model=list[schema.BookingOut])
def my_bookings(db: Session = Depends(get_db),
                current_user: models.User = Depends(oauth2.get_current_user)):
    return (db.query(models.Booking)
              .filter(models.Booking.user_id == current_user.user_id)
              .order_by(models.Booking.booking_id.desc()).all())


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_booking(booking_id: int,
                   db: Session = Depends(get_db),
                   current_user: models.User = Depends(oauth2.get_current_user)):
    booking = db.query(models.Booking).filter(models.Booking.booking_id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    # users can cancel only their own bookings; admins can cancel any
    if booking.user_id != current_user.user_id and current_user.designation != "admin":
        raise HTTPException(status_code=403, detail="Not allowed to cancel this booking")

    db.delete(booking)          # the seat becomes free again
    db.commit()