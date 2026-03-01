from rest_framework import generics, permissions, filters
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User, AuditLog
from .permissions import IsAdmin
from .serializers import AuditLogSerializer, UserCreateSerializer, UserSerializer
from .utils import log_action


class UserListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/users/        — Admin: list all users
    POST /api/users/        — Admin: create a new user
    """
    queryset = User.objects.all().order_by('username')
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering_fields = ['username', 'date_joined']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return UserCreateSerializer
        return UserSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        log_action(
            user=self.request.user,
            action=AuditLog.ACTION_CREATE_USER,
            model_name='User',
            object_id=user.pk,
            details={'username': user.username, 'role': user.role},
            request=self.request,
        )


class UserDetailAPIView(generics.RetrieveUpdateAPIView):
    """
    GET   /api/users/<pk>/  — Admin: retrieve a user
    PATCH /api/users/<pk>/  — Admin: update a user
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]

    def perform_update(self, serializer):
        user = serializer.save()
        log_action(
            user=self.request.user,
            action=AuditLog.ACTION_UPDATE_USER,
            model_name='User',
            object_id=user.pk,
            details={'username': user.username},
            request=self.request,
        )


class AuditLogListAPIView(generics.ListAPIView):
    """
    GET /api/audit-log/  — Admin only, read-only
    """
    queryset = AuditLog.objects.select_related('user').order_by('-timestamp')
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['action', 'user__username', 'ip_address']
    ordering_fields = ['timestamp', 'action']


class CurrentUserAPIView(APIView):
    """
    GET /api/me/  — Returns the currently authenticated user's details.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
