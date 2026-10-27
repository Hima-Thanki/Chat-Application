from django.db import models
from django.conf import settings
from django.db.models import Q
from django.utils import timezone


class Room(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Conversation(models.Model):
    first_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="direct_conversations_as_first",
    )
    second_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="direct_conversations_as_second",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["first_user", "second_user"],
                name="unique_direct_conversation_users",
            ),
            models.CheckConstraint(
                condition=~Q(first_user=models.F("second_user")),
                name="direct_conversation_distinct_users",
            ),
        ]

    def other_user(self, user):
        if user.pk == self.first_user_id:
            return self.second_user
        if user.pk == self.second_user_id:
            return self.first_user
        raise ValueError("User is not a participant in this conversation.")

    def __str__(self):
        return f"{self.first_user} and {self.second_user}"


class Message(models.Model):
    value = models.CharField(max_length=1000000)
    date = models.DateTimeField(default=timezone.now)
    user = models.CharField(max_length=150)
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="sent_chat_messages",
        null=True,
        blank=True,
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True,
    )
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["date", "id"]
        indexes = [
            models.Index(fields=["room", "date"]),
            models.Index(fields=["conversation", "date"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(room__isnull=False, conversation__isnull=True)
                    | Q(room__isnull=True, conversation__isnull=False)
                ),
                name="message_has_exactly_one_chat",
            ),
        ]

    def __str__(self):
        return f"{self.user}: {self.value[:50]}"