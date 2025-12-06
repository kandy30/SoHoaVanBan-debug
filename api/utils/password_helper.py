# api/utils/password_helper.py
from django.contrib.auth.hashers import make_password, check_password


def hash_password(raw_password: str) -> str:
    """
    Hash mật khẩu thô bằng thuật toán mặc định của Django (PBKDF2 + SHA256).
    """
    return make_password(raw_password)


def verify_password(raw_password: str, hashed_password: str) -> bool:
    """
    Kiểm tra mật khẩu thô có khớp với hash đã lưu không.
    """
    return check_password(raw_password, hashed_password)
