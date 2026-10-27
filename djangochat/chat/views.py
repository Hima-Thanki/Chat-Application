from django.shortcuts import get_object_or_404, redirect, render
from chat.models import Room, Message
from django.http import HttpResponseNotAllowed, JsonResponse
from django.urls import reverse
from urllib.parse import urlencode
from .forms import JoinRoomForm, MessageForm

def home(request):
    return render(request, "home.html", {"form": JoinRoomForm()})

def room(request, room):
    username = request.GET.get('username')
    room_details = get_object_or_404(Room, name=room)
    return render(request, 'room.html', {
        'username': username,
        'room': room_details.name,
        'room_details': room_details
    })

def checkview(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    form = JoinRoomForm(request.POST)
    if not form.is_valid():
        return render(request, "home.html", {"form": form}, status=400)

    room, _ = Room.objects.get_or_create(name=form.cleaned_data["room_name"])
    url = reverse("room", kwargs={"room": room.name})
    query = urlencode({"username": form.cleaned_data["username"]})
    return redirect(f"{url}?{query}")

def send(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    form = MessageForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)

    room = get_object_or_404(Room, pk=form.cleaned_data["room_id"])
    Message.objects.create(
        value=form.cleaned_data["message"],
        user=form.cleaned_data["username"],
        room=room,
    )
    return JsonResponse({"status": "sent"}, status=201)

def getMessages(request, room):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    room_details = get_object_or_404(Room, name=room)
    messages = room_details.messages.values("id", "value", "date", "user")
    return JsonResponse({"messages": list(messages)})