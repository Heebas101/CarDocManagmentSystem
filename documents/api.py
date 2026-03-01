from rest_framework import generics, permissions, filters

from accounts.permissions import IsAdmin, IsAdminOrReadOnly

from .models import DocumentTemplate, GeneratedDocument
from .serializers import DocumentTemplateSerializer, GeneratedDocumentSerializer


class DocumentTemplateListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/documents/templates/  — Any authenticated user: list active templates
    POST /api/documents/templates/  — Admin only: create a template
    """
    serializer_class = DocumentTemplateSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']

    def get_queryset(self):
        # Non-admins only see active templates
        qs = DocumentTemplate.objects.all()
        if not self.request.user.role == 'admin':
            qs = qs.filter(is_active=True)
        return qs


class DocumentTemplateDetailAPIView(generics.RetrieveUpdateAPIView):
    """
    GET   /api/documents/templates/<pk>/  — Any authenticated user
    PATCH /api/documents/templates/<pk>/  — Admin only
    """
    queryset = DocumentTemplate.objects.all()
    serializer_class = DocumentTemplateSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]


class GeneratedDocumentListAPIView(generics.ListAPIView):
    """
    GET /api/documents/generated/  — Any authenticated user: list generated docs
    Admins see all; general users see all (read-only).
    """
    serializer_class = GeneratedDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['record__reference_number', 'template__name']
    ordering_fields = ['generated_at']

    def get_queryset(self):
        return GeneratedDocument.objects.select_related(
            'record', 'template', 'generated_by'
        ).order_by('-generated_at')


class GeneratedDocumentDetailAPIView(generics.RetrieveAPIView):
    """
    GET /api/documents/generated/<pk>/  — Any authenticated user
    """
    queryset = GeneratedDocument.objects.select_related('record', 'template', 'generated_by')
    serializer_class = GeneratedDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
