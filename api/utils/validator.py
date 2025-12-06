# api/utils/validator.py
import re
from rest_framework.exceptions import ValidationError

USERNAME_REGEX = re.compile(r"^[A-Za-z0-9_.-]+$")


def validate_username(username: str):
    if not username or len(username) < 3:
        raise ValidationError({"username": "Username phải có ít nhất 3 ký tự."})
    if not USERNAME_REGEX.match(username):
        raise ValidationError({"username": "Username chỉ chứa chữ, số và _ . -"})


def validate_password(password: str):
    if not password or len(password) < 6:
        raise ValidationError({"password": "Password phải có ít nhất 6 ký tự."})

    # Nếu muốn kiểm tra độ mạnh hơn:
    if not re.search(r"[A-Z]", password):
        raise ValidationError({"password": "Password phải có ít nhất 1 chữ hoa."})
    if not re.search(r"[a-z]", password):
        raise ValidationError({"password": "Password phải có ít nhất 1 chữ thường."})
    if not re.search(r"[0-9]", password):
        raise ValidationError({"password": "Password phải có ít nhất 1 chữ số."})
    if not re.search(r"[@$!%*?&]", password):
        raise ValidationError(
            {"password": "Password phải có ít nhất 1 ký tự đặc biệt (@$!%*?&)."}
        )
