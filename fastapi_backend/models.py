from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "auth_user"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String)

class Table(Base):
    __tablename__ = "tables_table"
    id = Column(Integer, primary_key=True, index=True)
    number = Column(Integer)
    capacity = Column(Integer)
    is_available = Column(Integer)  # SQLite does not have a native Boolean type; Django uses Integer for bool

class Reservation(Base):
    __tablename__ = "reservations_reservation"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String)
    date = Column(String)  # SQLite 'date' type is stored as text
    time = Column(String)  # SQLite 'time' type is stored as text
    guests = Column(Integer)
    table_id = Column(Integer)
    user_id = Column(Integer)
