from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Conversation, Message, Room


User = get_user_model()


class ChatViewTests(TestCase):
    def create_user(self, email):
        return User.objects.create_user(
            username=email.lower(),
            email=email.lower(),
            password="Test-password-123!",
        )

    def create_conversation(self, first, second):
        first_user, second_user = sorted((first, second), key=lambda user: user.pk)
        return Conversation.objects.create(
            first_user=first_user,
            second_user=second_user,
        )

    def test_home_page_offers_account_creation(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create account")

    def test_dashboard_ignores_legacy_rooms_without_a_name(self):
        user = self.create_user("alice@example.com")
        Room.objects.create(name="")
        Room.objects.create(name="lobby")
        self.client.force_login(user)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "lobby")
        self.assertEqual(
            list(response.context["rooms"].values_list("name", flat=True)),
            ["lobby"],
        )

    def test_registration_creates_account_and_signs_user_in(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "Alice@example.com",
                "password1": "Test-password-123!",
                "password2": "Test-password-123!",
            },
        )

        user = User.objects.get(email="alice@example.com")
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_email_is_rejected_case_insensitively(self):
        self.create_user("alice@example.com")

        response = self.client.post(
            reverse("register"),
            {
                "email": "ALICE@example.com",
                "password1": "Test-password-123!",
                "password2": "Test-password-123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 1)
        self.assertContains(response, "already exists")

    def test_user_can_sign_in_with_case_insensitive_email(self):
        user = self.create_user("alice@example.com")

        response = self.client.post(
            reverse("login"),
            {"email": "ALICE@example.com", "password": "Test-password-123!"},
        )

        self.assertRedirects(response, reverse("home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_invalid_login_is_rejected(self):
        response = self.client.post(
            reverse("login"),
            {"email": "nobody@example.com", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_private_chat_routes_require_sign_in(self):
        alice = self.create_user("alice@example.com")
        bob = self.create_user("bob@example.com")
        conversation = self.create_conversation(alice, bob)

        response = self.client.get(
            reverse("direct_conversation", kwargs={"conversation_id": conversation.pk})
        )

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('direct_conversation', kwargs={'conversation_id': conversation.pk})}",
        )

    def test_message_apis_return_json_unauthorized_instead_of_redirecting(self):
        room = Room.objects.create(name="lobby")

        response = self.client.get(
            reverse("getMessages", kwargs={"room": room.name})
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {"error": "Authentication required."})

    def test_starting_private_chat_creates_one_reusable_conversation(self):
        alice = self.create_user("alice@example.com")
        bob = self.create_user("bob@example.com")
        self.client.force_login(alice)

        response = self.client.post(
            reverse("start_conversation"), {"email": "BOB@example.com"}
        )
        conversation = Conversation.objects.get()

        self.assertRedirects(
            response,
            reverse("direct_conversation", kwargs={"conversation_id": conversation.pk}),
        )
        self.assertEqual({conversation.first_user, conversation.second_user}, {alice, bob})

        self.client.post(reverse("start_conversation"), {"email": "bob@example.com"})
        self.assertEqual(Conversation.objects.count(), 1)

    def test_users_cannot_start_a_chat_with_themselves(self):
        alice = self.create_user("alice@example.com")
        self.client.force_login(alice)

        response = self.client.post(
            reverse("start_conversation"), {"email": "alice@example.com"}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Conversation.objects.count(), 0)

    def test_only_conversation_participants_can_view_messages(self):
        alice = self.create_user("alice@example.com")
        bob = self.create_user("bob@example.com")
        eve = self.create_user("eve@example.com")
        conversation = self.create_conversation(alice, bob)
        self.client.force_login(eve)

        page = self.client.get(
            reverse("direct_conversation", kwargs={"conversation_id": conversation.pk})
        )
        messages = self.client.get(
            reverse("get_direct_messages", kwargs={"conversation_id": conversation.pk})
        )

        self.assertEqual(page.status_code, 404)
        self.assertEqual(messages.status_code, 404)

    def test_participant_can_open_private_chat_page(self):
        alice = self.create_user("alice@example.com")
        bob = self.create_user("bob@example.com")
        conversation = self.create_conversation(alice, bob)
        self.client.force_login(alice)

        response = self.client.get(
            reverse("direct_conversation", kwargs={"conversation_id": conversation.pk})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "bob@example.com")
        self.assertContains(response, 'data-current-username="alice@example.com"')
        self.assertContains(
            response,
            ".message.incoming { align-self: flex-start; margin-right: 12%;",
        )
        self.assertContains(
            response,
            ".message.outgoing { align-self: flex-end; margin-left: 12%;",
        )
        self.assertContains(
            response,
            reverse("get_direct_messages", kwargs={"conversation_id": conversation.pk}),
        )

    def test_private_message_sender_comes_from_signed_in_account(self):
        alice = self.create_user("alice@example.com")
        bob = self.create_user("bob@example.com")
        conversation = self.create_conversation(alice, bob)
        self.client.force_login(alice)

        response = self.client.post(
            reverse("send_direct_message"),
            {
                "conversation_id": conversation.pk,
                "message": "Hello Bob",
                "username": "bob@example.com",
            },
        )
        message = Message.objects.get()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(message.sender, alice)
        self.assertEqual(message.conversation, conversation)
        self.assertIsNone(message.room)

    def test_nonparticipant_cannot_send_private_message(self):
        alice = self.create_user("alice@example.com")
        bob = self.create_user("bob@example.com")
        eve = self.create_user("eve@example.com")
        conversation = self.create_conversation(alice, bob)
        self.client.force_login(eve)

        response = self.client.post(
            reverse("send_direct_message"),
            {"conversation_id": conversation.pk, "message": "Intrusion"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Message.objects.count(), 0)

    def test_private_message_polling_returns_recent_and_incremental_messages(self):
        alice = self.create_user("alice@example.com")
        bob = self.create_user("bob@example.com")
        conversation = self.create_conversation(alice, bob)
        for index in range(55):
            Message.objects.create(
                conversation=conversation,
                sender=alice,
                user=alice.username,
                value=f"Message {index}",
            )
        self.client.force_login(bob)
        url = reverse(
            "get_direct_messages", kwargs={"conversation_id": conversation.pk}
        )

        initial = self.client.get(url)
        messages = initial.json()["messages"]
        self.assertEqual(messages[0]["user"], alice.username)
        Message.objects.create(
            conversation=conversation,
            sender=bob,
            user=bob.username,
            value="New message",
        )
        incremental = self.client.get(
            url, {"after_id": messages[-1]["id"]}
        )

        self.assertEqual(len(messages), 50)
        self.assertEqual(len(incremental.json()["messages"]), 1)
        self.assertEqual(
            incremental.json()["messages"][-1]["value"], "New message"
        )
        self.assertEqual(
            incremental.json()["messages"][-1]["user"], bob.username
        )

    def test_public_rooms_require_accounts_and_use_account_identity(self):
        alice = self.create_user("alice@example.com")
        room = Room.objects.create(name="lobby")
        self.client.force_login(alice)

        response = self.client.post(
            reverse("send"),
            {"room_id": room.pk, "message": "Hello", "username": "forged"},
        )
        message = Message.objects.get()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(message.sender, alice)
        self.assertEqual(message.user, alice.username)
        self.assertEqual(message.room, room)

    def test_message_polling_rejects_invalid_cursor(self):
        alice = self.create_user("alice@example.com")
        room = Room.objects.create(name="lobby")
        self.client.force_login(alice)

        response = self.client.get(
            reverse("getMessages", kwargs={"room": room.name}),
            {"after_id": "not-a-number"},
        )

        self.assertEqual(response.status_code, 400)
