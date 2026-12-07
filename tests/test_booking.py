import asyncio
import os
from uuid import uuid4

import httpx
from dotenv import load_dotenv


load_dotenv(".env")


async def login_headers(
    client: httpx.AsyncClient, username: str, password: str
) -> dict[str, str]:
    response = await client.post(
        "/auth/login", json={"username": username, "password": password}
    )
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def register_and_login(client: httpx.AsyncClient) -> dict[str, str]:
    username = f"test_{uuid4().hex}"
    password = "booking-test-password"
    response = await client.post(
        "/auth/register", json={"username": username, "password": password}
    )
    assert response.status_code == 201, response.text
    return await login_headers(client, username, password)


async def create_room(client: httpx.AsyncClient) -> int:
    response = await client.post("/rooms", json={"name": "new_name", "capacity": 1})
    assert response.status_code == 201, response.text
    return response.json()["id"]


async def create_slot(
    client: httpx.AsyncClient,
    room_id: int,
    starts_at: str = "2026-11-30T15:00:00+03:00",
    ends_at: str = "2026-11-30T16:00:00+03:00",
) -> int:
    response = await client.post(
        f"/rooms/{room_id}/slots",
        json={"starts_at": starts_at, "ends_at": ends_at},
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


async def booking_check():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", trust_env=False) as client:
        headers = await register_and_login(client)
        room_id = await create_room(client)
        slot_id = await create_slot(client, room_id)

        first, second = await asyncio.gather(
            client.post("/bookings", json={"slot_id": slot_id}, headers=headers),
            client.post("/bookings", json={"slot_id": slot_id}, headers=headers),
        )
        assert sorted([first.status_code, second.status_code]) == [201, 409]

        created_booking = first if first.status_code == 201 else second
        booking_id = created_booking.json()["id"]
        deleted = await client.delete(f"/bookings/{booking_id}", headers=headers)
        assert deleted.status_code == 204, deleted.text


async def delete_only_owner():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", trust_env=False) as client:
        owner_headers = await register_and_login(client)
        other_headers = await register_and_login(client)
        room_id = await create_room(client)
        slot_id = await create_slot(client, room_id)

        booking = await client.post(
            "/bookings", json={"slot_id": slot_id}, headers=owner_headers
        )
        assert booking.status_code == 201, booking.text
        booking_url = f"/bookings/{booking.json()['id']}"

        denied = await client.delete(booking_url, headers=other_headers)
        assert denied.status_code == 403, denied.text

        deleted = await client.delete(booking_url, headers=owner_headers)
        assert deleted.status_code == 204, deleted.text


async def delete_room_with_booking_slot():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", trust_env=False) as client:
        owner_headers = await register_and_login(client)
        admin_headers = await login_headers(
            client, os.environ["ADMIN_NAME"], os.environ["ADMIN_PASSWORD"]
        )
        room_id = await create_room(client)
        booked_slot_id = await create_slot(client, room_id)
        free_slot_id = await create_slot(
            client, room_id, "2026-11-30T16:00:00+03:00", "2026-11-30T17:00:00+03:00"
        )

        booking = await client.post(
            "/bookings", json={"slot_id": booked_slot_id}, headers=owner_headers
        )
        assert booking.status_code == 201, booking.text
        booking_id = booking.json()["id"]

        denied = await client.delete(f"/rooms/{room_id}", headers=admin_headers)
        assert denied.status_code == 409, denied.text

        slots = await client.get(f"/rooms/{room_id}/slots")
        assert slots.status_code == 200, slots.text
        assert {slot["id"] for slot in slots.json()} == {booked_slot_id, free_slot_id}

        deleted_booking = await client.delete(
            f"/bookings/{booking_id}", headers=owner_headers
        )
        assert deleted_booking.status_code == 204, deleted_booking.text

        deleted_room = await client.delete(f"/rooms/{room_id}", headers=admin_headers)
        assert deleted_room.status_code == 204, deleted_room.text


def test_run_booking_check():
    asyncio.run(booking_check())


def test_run_delete_only_owner():
    asyncio.run(delete_only_owner())


def test_run_delete_room_with_booking_slot():
    asyncio.run(delete_room_with_booking_slot())
