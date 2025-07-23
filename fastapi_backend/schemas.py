
from pydantic import BaseModel

class TokenRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserInDB(BaseModel):
    id: int
    username: str
    email: str
    password: str
from datetime import datetime

class TableOut(BaseModel):
    id: int
    number: int
    capacity: int
    is_available: int
    class Config:
        orm_mode = True


class ReservationCreate(BaseModel):
    table_id: int
    date: str  # 'YYYY-MM-DD'
    time: str  # 'HH:MM:SS'
    guests: int


class ReservationOut(BaseModel):
    id: int
    table_id: int
    date: str
    time: str
    guests: int
    class Config:
        orm_mode = True
