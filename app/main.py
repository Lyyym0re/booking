from fastapi import FastAPI

from app.api import auth, bookings, rooms

app = FastAPI()
app.include_router(rooms.router)
app.include_router(bookings.router)
app.include_router(auth.router)
