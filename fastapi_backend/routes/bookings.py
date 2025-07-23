from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from models import Table, Reservation
from schemas import TableOut, ReservationCreate, ReservationOut
from utils.deps import get_db, get_current_user

router = APIRouter()

# 1. GET /tables/ (no auth)
@router.get("/tables/", response_model=list[TableOut])
def list_tables(db: Session = Depends(get_db)):
    return db.query(Table).all()


# 1b. GET /tables/available/ (no auth)
from fastapi import Query
from sqlalchemy import and_

@router.get("/tables/available/", response_model=list[TableOut])
def available_tables(
    date: str = Query(..., description="Date in YYYY-MM-DD format"),
    time: str = Query(..., description="Time in HH:MM:SS format"),
    db: Session = Depends(get_db)
):
    from datetime import datetime, timedelta
    try:
        req_time = datetime.strptime(time, "%H:%M:%S")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid time format. Use HH:MM:SS.")

    # Find all reservations for the date
    reservations = db.query(Reservation).filter(Reservation.date == date).all()
    unavailable_table_ids = set()
    for r in reservations:
        try:
            res_time = datetime.strptime(r.time, "%H:%M:%S")
        except ValueError:
            continue
        # Check for overlap (30 min duration, no partial overlap)
        req_start = req_time
        req_end = req_time + timedelta(minutes=30)
        res_start = res_time
        res_end = res_time + timedelta(minutes=30)
        # If the requested slot overlaps with an existing reservation, mark table as unavailable
        if not (req_end <= res_start or req_start >= res_end):
            unavailable_table_ids.add(r.table_id)

    # Return tables not in unavailable_table_ids
    available_tables = db.query(Table).filter(~Table.id.in_(unavailable_table_ids)).all()
    return available_tables


# 2. POST /book/ (auth required)
@router.post("/book/")
def book_table(
    reservation: ReservationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Validate date and time are in the future
    try:
        reservation_dt = datetime.strptime(f"{reservation.date} {reservation.time}", "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date or time format. Use YYYY-MM-DD and HH:MM:SS.")
    if reservation_dt <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="Reservation time must be in the future.")

    # Check for conflicts: same table, same date, time within ±30 minutes
    all_reservations = db.query(Reservation).filter(
        Reservation.table_id == reservation.table_id,
        Reservation.date == reservation.date
    ).all()
    req_time = datetime.strptime(reservation.time, "%H:%M:%S")
    for r in all_reservations:
        existing_time = datetime.strptime(r.time, "%H:%M:%S")
        if abs((existing_time - req_time).total_seconds()) < 30 * 60:
            raise HTTPException(status_code=409, detail="Time unavailable.")

    new_res = Reservation(
        table_id=reservation.table_id,
        user_id=current_user.id,
        email=current_user.email,
        date=reservation.date,
        time=reservation.time,
        guests=reservation.guests
    )
    db.add(new_res)
    db.commit()
    db.refresh(new_res)
    return {"message": "Reservation successful", "reservation_id": new_res.id}

# 3. DELETE /cancel/{reservation_id}/ (auth required)
@router.delete("/cancel/{reservation_id}/")
def cancel_reservation(reservation_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found.")
    if reservation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to cancel this reservation.")
    db.delete(reservation)
    db.commit()
    return {"message": "Reservation cancelled."}

# 4. GET /reservations/ (auth required)
@router.get("/reservations/", response_model=list[ReservationOut])
def get_my_reservations(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(Reservation).filter(Reservation.user_id == current_user.id).order_by(Reservation.date, Reservation.time).all()


# 5. GET /reservations/{reservation_id}/ (auth required)
@router.get("/reservations/{reservation_id}/", response_model=ReservationOut)
def get_reservation(reservation_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id, Reservation.user_id == current_user.id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found.")
    return reservation

# 6. PUT /reservations/{reservation_id}/ (auth required)
from pydantic import BaseModel

class ReservationUpdate(BaseModel):
    table_id: int | None = None
    date: str | None = None  # 'YYYY-MM-DD'
    time: str | None = None  # 'HH:MM:SS'
    guests: int | None = None

@router.put("/reservations/{reservation_id}/", response_model=ReservationOut)
def update_reservation(
    reservation_id: int,
    update: ReservationUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    from datetime import datetime, timedelta
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id, Reservation.user_id == current_user.id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found.")

    # Prepare new values
    new_table_id = update.table_id if update.table_id is not None else reservation.table_id
    new_date = update.date if update.date is not None else reservation.date
    new_time = update.time if update.time is not None else reservation.time
    new_guests = update.guests if update.guests is not None else reservation.guests

    # Check for conflicts: same table, same date, time within ±30 minutes (excluding this reservation)
    try:
        req_time = datetime.strptime(new_time, "%H:%M:%S")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid time format. Use HH:MM:SS.")
    all_reservations = db.query(Reservation).filter(
        Reservation.table_id == new_table_id,
        Reservation.date == new_date,
        Reservation.id != reservation_id
    ).all()
    for r in all_reservations:
        try:
            existing_time = datetime.strptime(r.time, "%H:%M:%S")
        except ValueError:
            continue
        if abs((existing_time - req_time).total_seconds()) < 30 * 60:
            raise HTTPException(status_code=409, detail="Time slot unavailable")

    # Update fields
    reservation.table_id = new_table_id
    reservation.date = new_date
    reservation.time = new_time
    reservation.guests = new_guests
    db.commit()
    db.refresh(reservation)
    return reservation
