from fastapi import FastAPI
from app.api.rooms import router as router_rooms
from app.api.bookings import router as router_bookings

app = FastAPI()
app.include_router(router_rooms)
app.include_router(router_bookings)