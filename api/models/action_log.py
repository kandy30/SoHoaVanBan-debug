# api/models/action_log.py
from django.db import models
from .user import User


class ActionLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    action = models.TextField()
    entity = models.CharField(max_length=100)
    entity_id = models.IntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.action}"
