from fastapi import FastAPI
from app.api.rooms import router as router_rooms

app = FastAPI()
app.include_router(router_rooms)