
from fastapi import FastAPI
from routes import test, auth, protected, bookings

app = FastAPI()

app.include_router(test.router)
app.include_router(auth.router)
app.include_router(protected.router)
app.include_router(bookings.router)
