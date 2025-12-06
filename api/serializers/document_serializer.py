from rest_framework import serializers
from api.models.document import Document

class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = "__all__"
        read_only_fields = ["created_by", "updated_by", "created_at", "updated_at"]
