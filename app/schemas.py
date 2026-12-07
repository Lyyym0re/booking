from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
    AwareDatetime,
    StringConstraints,
)


class RoomsSchemas(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    capacity: int | None = None


class CreateRoomsSchemas(BaseModel):
    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=100
        ),
    ]
    capacity: int | None = Field(gt=0, default=None)


class SlotsSchemas(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    room_id: int
    starts_at: AwareDatetime
    ends_at: AwareDatetime


class CreateSlotsSchemas(BaseModel):
    @model_validator(mode="after")
    def check_time_range(self):
        if self.starts_at >= self.ends_at:
            raise ValueError("Конец должен быть позже начала")
        return self

    starts_at: AwareDatetime
    ends_at: AwareDatetime


class CreateBookingSchemas(BaseModel):
    slot_id: int = Field(gt=0)


class BookingSchemas(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slot_id: int


class UserCredentialsSchemas(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1)


class UserSchemas(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
