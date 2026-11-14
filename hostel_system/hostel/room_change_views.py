from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .booking import beds_taken
from .decorators import staff_required
from .forms import RoomChangeForm
from .models import Room, RoomChangeRequest, Tenant
from .room_change import (
    CannotChange, approve_room_change, cancel_room_change,
    reject_room_change, request_room_change,
)


@login_required
def change_room(request):
    if request.user.is_staff:
        return redirect("room_changes")

    tenant = Tenant.objects.filter(user=request.user).select_related("room").first()
    if tenant is None:
        return redirect("book_rooms")

    waiting = RoomChangeRequest.objects.filter(
        tenant=tenant, status="Pending"
    ).select_related("to_room").first()
    history = RoomChangeRequest.objects.filter(tenant=tenant).exclude(
        status="Pending"
    ).select_related("from_room", "to_room").order_by("-created_at")[:5]

    # Only rooms that still have a free bed and not the room they live in.
    free_ids = [
        room.id for room in Room.objects.exclude(id=tenant.room_id)
        if beds_taken(room) < room.capacity
    ]
    rooms = Room.objects.filter(id__in=free_ids).order_by("room_number")

    if request.method == "POST":
        form = RoomChangeForm(request.POST, rooms=rooms)
        if form.is_valid():
            try:
                request_room_change(
                    tenant, form.cleaned_data["room"], form.cleaned_data["reason"]
                )
            except CannotChange as error:
                messages.error(request, str(error))
            else:
                messages.success(request, "Your request was sent. The manager will decide.")
            return redirect("change_room")
    else:
        form = RoomChangeForm(rooms=rooms)

    return render(request, "hostel/change_room.html", {
        "tenant": tenant,
        "form": form,
        "waiting": waiting,
        "history": history,
        "has_rooms": rooms.exists(),
    })


@login_required
@require_POST
def cancel_change(request, request_id):
    tenant = Tenant.objects.filter(user=request.user).first()
    if tenant is not None and cancel_room_change(request_id, tenant):
        messages.success(request, "Your request was cancelled.")
    else:
        messages.error(request, "That request cannot be cancelled.")
    return redirect("change_room")


@staff_required
def room_changes_list(request):
    changes = RoomChangeRequest.objects.select_related(
        "tenant", "from_room", "to_room"
    ).order_by("-created_at")
    return render(request, "hostel/room_changes.html", {"changes": changes})


@staff_required
@require_POST
def approve_change_page(request, request_id):
    get_object_or_404(RoomChangeRequest, id=request_id)
    try:
        tenant = approve_room_change(request_id)
    except CannotChange as error:
        messages.error(request, str(error))
    else:
        messages.success(
            request,
            f"{tenant.full_name} moved to room {tenant.room.room_number}.",
        )
    return redirect("room_changes")


@staff_required
@require_POST
def reject_change_page(request, request_id):
    get_object_or_404(RoomChangeRequest, id=request_id)
    if reject_room_change(request_id):
        messages.success(request, "Request rejected.")
    else:
        messages.error(request, "That request cannot be rejected.")
    return redirect("room_changes")