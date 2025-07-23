from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Table

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/ping")
def ping(db: Session = Depends(get_db)):
    tables = db.query(Table).all()
    return {"tables": [t.number for t in tables]}
