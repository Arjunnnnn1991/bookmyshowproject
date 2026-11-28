from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Designation(str, Enum):
    user = "user"
    admin = "admin"


# ---------- Users ----------
class UserCreate(BaseModel):
    """Public registration. No designation: every new account is a normal user."""
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class UserOut(BaseModel):
    user_id: int
    email: EmailStr
    designation: str

    model_config = ConfigDict(from_attributes=True)


class DesignationUpdate(BaseModel):
    """For an admin-only route that promotes or demotes someone."""
    designation: Designation

    @field_validator("designation", mode="before")
    @classmethod
    def normalize_designation(cls, v):
        if isinstance(v, str):
            return v.strip().lower()
        return v


class TokenData(BaseModel):
    id: Optional[int] = None


# ---------- Theaters ----------
class TheaterCreate(BaseModel):
    city: str
    rating: float = Field(ge=0, le=5)
    capacity: Optional[int] = Field(default=350, gt=0)


class TheaterOut(BaseModel):
    theater_id: int
    city: str
    rating: float
    capacity: Optional[int] = None
    listed_by: str

    model_config = ConfigDict(from_attributes=True)


# ---------- Movies ----------
class MovieCreate(BaseModel):
    movie_name: str
    movie_language: Optional[str] = "Hindi"
    movie_duration: int = Field(gt=0, le=600)   # minutes
    movie_genre: Optional[str] = None
    release_date: date


class MovieOut(MovieCreate):
    movie_id: int

    model_config = ConfigDict(from_attributes=True)


# ---------- Shows ----------
class ShowCreate(BaseModel):
    movie_id: int
    theater_id: int
    show_time: datetime
    price: int = Field(gt=0)


class ShowOut(ShowCreate):
    show_id: int

    model_config = ConfigDict(from_attributes=True)


# ---------- Bookings ----------
class BookingCreate(BaseModel):
    show_id: int
    seat_id: int


class BookingOut(BaseModel):
    booking_id: int
    user_id: int
    show_id: int
    seat_id: int

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str