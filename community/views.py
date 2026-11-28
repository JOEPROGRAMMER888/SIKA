from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from .models import ChatRoom, ChatMessage, HubBooking

@api_view(["GET"])
@permission_classes([IsAuthenticatedOrReadOnly])
def room_list(request):
    rooms = ChatRoom.objects.filter(is_active=True)
    return Response([{"id": r.id, "name": r.name, "slug": r.slug, "description": r.description} for r in rooms])

@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def room_messages(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id, is_active=True)
    if request.method == "POST":
        body = (request.data.get("body") or "").strip()
        if not body:
            return Response({"detail": "Message cannot be empty."}, status=400)
        msg = ChatMessage.objects.create(room=room, sender=request.user, body=body)
        return Response({
            "id": msg.id,
            "sender": f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
            "body": msg.body,
            "created_at": msg.created_at,
        }, status=201)
    msgs = room.messages.filter(flagged=False).select_related("sender")[:50]
    return Response([
        {
            "id": m.id,
            "sender": f"{m.sender.first_name} {m.sender.last_name}".strip() or m.sender.username,
            "body": m.body,
            "created_at": m.created_at,
        }
        for m in reversed(list(msgs))
    ])

@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def my_bookings(request):
    if request.method == "POST":
        b = HubBooking.objects.create(
            user=request.user,
            resource=request.data.get("resource", "desk"),
            date=request.data.get("date"),
            time_slot=request.data.get("time_slot", "09:00 - 12:00"),
        )
        return Response({"id": b.id, "status": b.status}, status=201)
    qs = HubBooking.objects.filter(user=request.user).order_by("-date")
    return Response([
        {"id": b.id, "resource": b.get_resource_display(), "date": b.date, "time_slot": b.time_slot, "status": b.status}
        for b in qs
    ])
