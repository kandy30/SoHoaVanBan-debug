from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from api.auth import JWTAuthentication
from api.permissions import IsAdmin,IsEmployee
from api.models.document import Document
from django.db.models import Q
from api.serializers.document_serializer import DocumentSerializer


class CreateDocumentView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsEmployee]

    def post(self, request):
        serializer = DocumentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Tạo văn bản thành công", "data": serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ListDocumentsView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsEmployee]

    def get(self, request):
        documents = Document.objects.all().order_by("-created_at")
        serializer = DocumentSerializer(documents, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class RetrieveDocumentView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsEmployee]

    def get(self, request, pk):
        try:
            document = Document.objects.get(pk=pk)
        except Document.DoesNotExist:
            return Response({"detail": "Không tìm thấy văn bản."}, status=status.HTTP_404_NOT_FOUND)
        serializer = DocumentSerializer(document)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UpdateDocumentView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsEmployee]

    def put(self, request, pk):
        try:
            document = Document.objects.get(pk=pk)
        except Document.DoesNotExist:
            return Response({"detail": "Không tìm thấy văn bản."}, status=status.HTTP_404_NOT_FOUND)

        serializer = DocumentSerializer(document, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(updated_by=request.user)
            return Response({"message": "Cập nhật thành công", "data": serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteDocumentView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsAdmin]

    def delete(self, request, pk):
        try:
            document = Document.objects.get(pk=pk)
        except Document.DoesNotExist:
            return Response({"detail": "Không tìm thấy văn bản."}, status=status.HTTP_404_NOT_FOUND)

        document.delete()
        return Response({"message": "Xóa văn bản thành công."}, status=status.HTTP_204_NO_CONTENT)

class FilterDocumentsView(APIView):
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        keyword = request.GET.get("keyword")
        doc_type = request.GET.get("doc_type")
        issued_by = request.GET.get("issued_by")

        issued_from = request.GET.get("issued_from")
        issued_to = request.GET.get("issued_to")
        effective_from = request.GET.get("effective_from")
        effective_to = request.GET.get("effective_to")

        queryset = Document.objects.all()

        if keyword:
            queryset = queryset.filter(
                Q(title__icontains=keyword) |
                Q(doc_number__icontains=keyword) |
                Q(summary__icontains=keyword)
            )

        if doc_type:
            queryset = queryset.filter(doc_type__icontains=doc_type)

        if issued_by:
            queryset = queryset.filter(issued_by__icontains=issued_by)

        if issued_from:
            queryset = queryset.filter(issued_date__gte=issued_from)

        if issued_to:
            queryset = queryset.filter(issued_date__lte=issued_to)

        if effective_from:
            queryset = queryset.filter(effective_start_date__gte=effective_from)

        if effective_to:
            queryset = queryset.filter(effective_end_date__lte=effective_to)

        queryset = queryset.order_by("-issued_date")
        serializer = DocumentSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)