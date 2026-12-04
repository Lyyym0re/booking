import httpx
import asyncio


async def booking_check():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", trust_env=False) as client:
        new_room = await client.post("/rooms", json={"name": "new_name", "capacity": 1})
        assert new_room.status_code == 201
        new_room_json = new_room.json()
        new_slot = await client.post(f"/rooms/{new_room_json["id"]}/slots", json={
            "starts_at": "2026-11-30T15:00:00+03:00", "ends_at": "2026-11-30T16:00:00+03:00"
        })
        assert new_slot.status_code == 201
        new_slot_json = new_slot.json()
        first, second = await asyncio.gather(
            client.post("/bookings", json={"slot_id": new_slot_json["id"]}),
            client.post("/bookings", json={"slot_id": new_slot_json["id"]})
        )
        statuses = [first.status_code, second.status_code]
        statuses.sort()
        assert statuses == [201, 409]


def test_run():
    asyncio.run(booking_check())
