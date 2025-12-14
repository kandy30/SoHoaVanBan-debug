# api/models/document.py
from django.db import models
from .user import User


class Document(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    doc_number = models.CharField(max_length=100, null=True, blank=True)
    title = models.TextField()
    doc_type = models.CharField(max_length=100, null=True, blank=True)

    issued_date = models.DateField(null=True, blank=True)
    issued_by = models.CharField(max_length=255, null=True, blank=True)
    signer = models.CharField(max_length=255, null=True, blank=True)

    summary = models.TextField(null=True, blank=True)
    full_text = models.TextField(null=True, blank=True)

    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="draft")
    
    effective_start_date = models.DateField(null=True, blank=True)
    effective_end_date = models.DateField(null=True, blank=True)

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="docs_created")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="docs_updated")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
