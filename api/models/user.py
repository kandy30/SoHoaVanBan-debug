# api/models/user.py
import uuid
from django.db import models
from django.utils import timezone

class User(models.Model):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('employee', 'Employee'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=50, unique=True)
    email = models.CharField(max_length=50)
    password = models.CharField(max_length=255)  # stored hashed
    full_name = models.CharField(max_length=100, blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_authenticated(self):
        # luôn trả về True cho user đã load từ DB
        return True

    @property
    def is_anonymous(self):
        return False
    
    def __str__(self):
        return self.username
