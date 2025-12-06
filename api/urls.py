# api/urls.py
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from api.views.auth_views import LoginView, LogoutView
from api.views.user_views import (
    CreateUserView,
    ListUsersView,
    RetrieveUserView,
    UpdateUserView,
    DeleteUserView,
)
from api.views.document_views import (
    ListDocumentsView,
    CreateDocumentView,
    RetrieveDocumentView,
    UpdateDocumentView,
    DeleteDocumentView,
    FilterDocumentsView,
)
from api.views.ocr_views import OCRProcessView

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="api-login"),
    path("auth/logout/", LogoutView.as_view(), name="api-logout"),

    path("admin/users/", ListUsersView.as_view(), name="list_users"),
    path("admin/users/create/", CreateUserView.as_view(), name="create_user"),
    path("admin/users/<uuid:pk>/", RetrieveUserView.as_view(), name="retrieve_user"),
    path("admin/users/<uuid:pk>/update/", UpdateUserView.as_view(), name="update_user"),
    path("admin/users/<uuid:pk>/delete/", DeleteUserView.as_view(), name="delete_user"),

    path("documents/", ListDocumentsView.as_view(), name="list_documents"),
    path("documents/create/", CreateDocumentView.as_view(), name="create_document"),
    path("documents/<int:pk>/", RetrieveDocumentView.as_view(), name="retrieve_document"),
    path("documents/<int:pk>/update/", UpdateDocumentView.as_view(), name="update_document"),
    path("documents/<int:pk>/delete/", DeleteDocumentView.as_view(), name="delete_document"),
    path("documents/filter/", FilterDocumentsView.as_view(), name="filter_documents"),

    path("ocr/process/", OCRProcessView.as_view(), name="ocr_process"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)