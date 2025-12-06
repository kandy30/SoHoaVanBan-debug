# api/models/attachment.py
from django.db import models
from .document import Document


class Attachment(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="attachments")

    file_path = models.TextField()
    file_type = models.CharField(max_length=20, null=True, blank=True)

    ocr_raw = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attachment {self.id} - {self.file_type}"
