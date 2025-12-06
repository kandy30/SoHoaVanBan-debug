# api/models/ocr_log.py
from django.db import models
from .attachment import Attachment


class OcrLog(models.Model):
    attachment = models.ForeignKey(Attachment, on_delete=models.CASCADE, related_name="ocr_logs")

    engine = models.CharField(max_length=100, null=True, blank=True)
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    raw_text = models.TextField(null=True, blank=True)
    processed_text = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"OCR Log #{self.id}"
