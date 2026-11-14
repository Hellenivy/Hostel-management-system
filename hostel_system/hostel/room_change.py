from django.db import transaction
from django.db.models import F

from .booking import beds_taken
from .models import Room, RoomChangeRequest


class CannotChange(Exception):
    pass


def request_room_change(tenant, new_room, reason=""):
    if tenant.move_out_date:
        raise CannotChange("You have moved out.")
    if tenant.room_id is None:
        raise CannotChange("You do not have a room yet.")
    if tenant.room_id == new_room.id:
        raise CannotChange("You already live in this room.")
    if RoomChangeRequest.objects.filter(tenant=tenant, status="Pending").exists():
        raise CannotChange("You already have a request waiting.")

    return RoomChangeRequest.objects.create(
        tenant=tenant,
        from_room=tenant.room,
        to_room=new_room,
        reason=reason,
    )


def approve_room_change(request_id):
    with transaction.atomic():
        # Lock the request first, so it can never be approved twice.
        RoomChangeRequest.objects.filter(id=request_id).update(status=F("status"))
        change = RoomChangeRequest.objects.select_related("tenant").get(id=request_id)

        if change.status != "Pending":
            raise CannotChange(f"This request is already {change.status.lower()}.")

        # Lock the new room, then check that it still has a free bed.
        Room.objects.filter(id=change.to_room_id).update(capacity=F("capacity"))
        new_room = Room.objects.get(id=change.to_room_id)

        tenant = change.tenant
        if tenant.move_out_date or tenant.room is None:
            raise CannotChange("This tenant no longer has a room.")

        if beds_taken(new_room) >= new_room.capacity:
            raise CannotChange(f"Room {new_room.room_number} is full now.")

        # The new rent starts in the month of the change. The months before
        # it stay at the old rent, so we fix the difference with one number.
        old_room = tenant.room
        months_before = max(tenant.months_billed() - 1, 0)
        tenant.rent_adjustment += months_before * (old_room.rent_amount - new_room.rent_amount)

        tenant.room = new_room
        tenant.save()

        change.status = "Approved"
        change.save()
        return tenant


def reject_room_change(request_id):
    return RoomChangeRequest.objects.filter(id=request_id, status="Pending").update(status="Rejected") > 0


def cancel_room_change(request_id, tenant):
    # A tenant can only cancel their own request.
    return RoomChangeRequest.objects.filter(
        id=request_id, tenant=tenant, status="Pending"
    ).update(status="Cancelled") > 0