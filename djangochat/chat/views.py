from functools import wraps
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST
from .forms import (
    DirectMessageForm,
    EmailLoginForm,
    JoinRoomForm,
    MessageForm,
    RegistrationForm,
    StartConversationForm,
)
from .models import Conversation, Message, Room


User = get_user_model()


def api_login_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required."}, status=401)
        return view(request, *args, **kwargs)

    return wrapped


def _dashboard_context(request, room_form=None, conversation_form=None):
    conversations = Conversation.objects.filter(
        Q(first_user=request.user) | Q(second_user=request.user)
    ).select_related("first_user", "second_user")
    return {
        "rooms": Room.objects.exclude(name="").order_by("name"),
        "conversations": [
            {
                "conversation": conversation,
                "other_user": conversation.other_user(request.user),
            }
            for conversation in conversations
        ],
        "room_form": room_form if room_form is not None else JoinRoomForm(),
        "conversation_form": (
            conversation_form
            if conversation_form is not None
            else StartConversationForm()
        ),
    }


def home(request):
    if not request.user.is_authenticated:
        return render(request, "home.html")
    return render(request, "home.html", _dashboard_context(request))


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("home")
    return render(request, "register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = EmailLoginForm(request.POST or None, request=request)
    if request.method == "POST" and form.is_valid():
        login(request, form.user)
        return redirect("home")
    return render(request, "login.html", {"form": form})


@require_POST
@login_required
def logout_view(request):
    logout(request)
    return redirect("home")


@require_POST
@login_required
def start_conversation(request):
    form = StartConversationForm(request.POST)
    if not form.is_valid():
        return render(
            request,
            "home.html",
            _dashboard_context(request, conversation_form=form),
            status=400,
        )

    other_user = User.objects.get(username__iexact=form.cleaned_data["email"])
    if other_user.pk == request.user.pk:
        form.add_error("email", "You cannot start a conversation with yourself.")
        return render(
            request,
            "home.html",
            _dashboard_context(request, conversation_form=form),
            status=400,
        )

    first_user, second_user = sorted(
        (request.user, other_user), key=lambda user: user.pk
    )
    conversation, _ = Conversation.objects.get_or_create(
        first_user=first_user, second_user=second_user
    )
    return redirect("direct_conversation", conversation_id=conversation.pk)


@require_GET
@login_required
def room(request, room):
    room_details = get_object_or_404(Room, name=room)
    return render(request, 'room.html', {
        'room': room_details.name,
        'room_details': room_details
    })


@require_POST
@login_required
def checkview(request):
    form = JoinRoomForm(request.POST)
    if not form.is_valid():
        return render(
            request,
            "home.html",
            _dashboard_context(request, room_form=form),
            status=400,
        )

    room, _ = Room.objects.get_or_create(name=form.cleaned_data["room_name"])
    return redirect("room", room=room.name)


@require_POST
@api_login_required
def send(request):
    form = MessageForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)

    room = get_object_or_404(Room, pk=form.cleaned_data["room_id"])
    Message.objects.create(
        value=form.cleaned_data["message"],
        user=request.user.get_username(),
        sender=request.user,
        room=room,
    )
    return JsonResponse({"status": "sent"}, status=201)


@require_GET
@api_login_required
def getMessages(request, room):
    room_details = get_object_or_404(Room, name=room)
    return _message_response(room_details.messages.all(), request)


@require_GET
@login_required
def direct_conversation(request, conversation_id):
    conversation = _get_user_conversation(request, conversation_id)
    return render(
        request,
        "room.html",
        {
            "conversation": conversation,
            "recipient": conversation.other_user(request.user),
        },
    )


@require_POST
@api_login_required
def send_direct_message(request):
    form = DirectMessageForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)

    conversation = _get_user_conversation(
        request, form.cleaned_data["conversation_id"]
    )
    Message.objects.create(
        value=form.cleaned_data["message"],
        user=request.user.get_username(),
        sender=request.user,
        conversation=conversation,
    )
    return JsonResponse({"status": "sent"}, status=201)


@require_GET
@api_login_required
def get_direct_messages(request, conversation_id):
    conversation = _get_user_conversation(request, conversation_id)
    return _message_response(conversation.messages.all(), request)


def _get_user_conversation(request, conversation_id):
    allowed = Conversation.objects.filter(
        Q(first_user=request.user) | Q(second_user=request.user)
    )
    return get_object_or_404(allowed, pk=conversation_id)


def _message_response(queryset, request):
    after_id = request.GET.get("after_id", "0")
    try:
        after_id = int(after_id)
    except (TypeError, ValueError):
        return JsonResponse({"error": "after_id must be a non-negative integer."}, status=400)
    if after_id < 0:
        return JsonResponse({"error": "after_id must be a non-negative integer."}, status=400)

    if after_id:
        selected = queryset.filter(pk__gt=after_id).order_by("pk")[:100]
    else:
        selected = list(queryset.order_by("-pk")[:50])
        selected.reverse()
    messages = []
    for message in selected:
        messages.append({
            "id": message.pk,
            "value": message.value[:2000],
            "date": message.date,
            "user": (
                message.sender.get_username() if message.sender_id else message.user
            ),
        })
    return JsonResponse({"messages": messages})