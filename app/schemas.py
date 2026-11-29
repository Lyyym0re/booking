from pydantic import BaseModel, ConfigDict

class RoomsSchemas(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    capacity: int | None = None