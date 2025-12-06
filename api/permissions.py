# api/permissions.py
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """
    Cho phép nếu user đã đăng nhập và role == 'admin'
    """

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and user.is_authenticated and getattr(user, "role", None) == "admin"
        )


class IsEmployee(BasePermission):
    """
    Cho phép nếu user đã đăng nhập và role == 'employee' hoặc 'admin'
    (admin cũng có quyền truy cập endpoint của employee)
    """

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "role", None) in ("employee", "admin")
        )
