from django.db import models
from django.utils import timezone

class Room(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Message(models.Model):
    value = models.CharField(max_length=2000)
    date = models.DateTimeField(default=timezone.now)
    user = models.CharField(max_length=80)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="messages")

    class Meta:
        ordering = ["date", "id"]
        indexes = [models.Index(fields=["room", "date"])]

    def __str__(self):
        return f"{self.user}: {self.value[:50]}"