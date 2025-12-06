# api/serializers/user_serializer.py
from rest_framework import serializers
from api.models.user import User
from api.utils.password_helper import hash_password
from api.utils.validator import validate_username, validate_password


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "password", "full_name", "role"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate_username(self, value):
        # dùng validator riêng
        validate_username(value)
        return value

    def validate_password(self, value):
        # dùng validator riêng
        validate_password(value)
        return value

    def create(self, validated_data):
        raw = validated_data.pop("password")
        validated_data["password"] = hash_password(raw)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        # nếu có password mới thì hash lại
        raw = validated_data.pop("password", None)
        if raw:
            validated_data["password"] = hash_password(raw)
        return super().update(instance, validated_data)
