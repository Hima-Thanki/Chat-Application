from django.test import TestCase
from django.urls import reverse
from .models import Message, Room


class ChatViewTests(TestCase):
    def test_home_page_renders_join_form(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter Room")

    def test_joining_room_creates_room_and_redirects(self):
        response = self.client.post(
            reverse("checkview"),
            {"room_name": "team chat", "username": "Alex"},
        )

        room = Room.objects.get(name="team chat")
        self.assertRedirects(
            response,
            f"{reverse('room', kwargs={'room': room.name})}?username=Alex",
        )

    def test_invalid_join_form_is_rejected(self):
        response = self.client.post(
            reverse("checkview"),
            {"room_name": " ", "username": "Alex"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Room.objects.count(), 0)

    def test_unknown_room_returns_not_found(self):
        response = self.client.get(reverse("room", kwargs={"room": "missing"}))

        self.assertEqual(response.status_code, 404)

    def test_send_creates_message_for_related_room(self):
        room = Room.objects.create(name="lobby")
        response = self.client.post(
            reverse("send"),
            {"room_id": room.pk, "username": "Alex", "message": "Hello"},
        )

        self.assertEqual(response.status_code, 201)
        message = Message.objects.get()
        self.assertEqual(message.room, room)
        self.assertEqual(message.value, "Hello")

    def test_invalid_message_is_rejected(self):
        room = Room.objects.create(name="lobby")
        response = self.client.post(
            reverse("send"),
            {"room_id": room.pk, "username": "Alex", "message": " "},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Message.objects.count(), 0)

    def test_messages_endpoint_only_returns_room_messages(self):
        room = Room.objects.create(name="lobby")
        other_room = Room.objects.create(name="other")
        Message.objects.create(room=room, user="Alex", value="<script>alert(1)</script>")
        Message.objects.create(room=other_room, user="Sam", value="Private to other room")

        response = self.client.get(reverse("getMessages", kwargs={"room": "lobby"}))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["messages"]), 1)
        self.assertEqual(
            response.json()["messages"][0]["value"], "<script>alert(1)</script>"
        )

    def test_chat_template_inserts_untrusted_text_as_text(self):
        Room.objects.create(name="lobby")
        response = self.client.get(reverse("room", kwargs={"room": "lobby"}))

        self.assertContains(response, '.text(message.value)')
