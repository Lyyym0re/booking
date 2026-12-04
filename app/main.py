from fastapi import FastAPI
from app.api.rooms import router as router_rooms
from app.api.bookings import router as router_bookings
from app.api.auth import router as router_auth

app = FastAPI()
app.include_router(router_rooms)
app.include_router(router_bookings)
app.include_router(router_auth)
