from rest_framework import generics, permissions, filters

from accounts.models import AuditLog
from accounts.permissions import IsAdminOrReadOnly
from accounts.utils import log_action

from .models import VehicleRecord
from .serializers import VehicleRecordSerializer


class VehicleRecordListCreateAPIView(generics.ListCreateAPIView):
    """
    GET  /api/records/  — Any authenticated user: list all records
    POST /api/records/  — Admin only: create a record
    """
    queryset = VehicleRecord.objects.select_related('created_by').order_by('-created_at')
    serializer_class = VehicleRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = [
        'reference_number', 'customer_first_name', 'customer_last_name',
        'customer_id_number', 'vehicle_vin', 'vehicle_registration_number',
        'vehicle_make', 'vehicle_model',
    ]
    ordering_fields = ['created_at', 'reference_number', 'customer_last_name']

    def perform_create(self, serializer):
        record = serializer.save(created_by=self.request.user)
        log_action(
            user=self.request.user,
            action=AuditLog.ACTION_CREATE_RECORD,
            model_name='VehicleRecord',
            object_id=record.pk,
            details={
                'reference_number': record.reference_number,
                'vin': record.vehicle_vin,
            },
            request=self.request,
        )


class VehicleRecordDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/records/<ref>/  — Any authenticated user
    PUT    /api/records/<ref>/  — Admin only
    PATCH  /api/records/<ref>/  — Admin only
    DELETE /api/records/<ref>/  — Admin only
    """
    queryset = VehicleRecord.objects.select_related('created_by')
    serializer_class = VehicleRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    lookup_field = 'reference_number'

    def perform_update(self, serializer):
        record = serializer.save()
        log_action(
            user=self.request.user,
            action=AuditLog.ACTION_UPDATE_RECORD,
            model_name='VehicleRecord',
            object_id=record.pk,
            details={
                'reference_number': record.reference_number,
                'changed_fields': list(serializer.validated_data.keys()),
            },
            request=self.request,
        )

    def perform_destroy(self, instance):
        log_action(
            user=self.request.user,
            action=AuditLog.ACTION_DELETE_RECORD,
            model_name='VehicleRecord',
            details={
                'reference_number': instance.reference_number,
                'vin': instance.vehicle_vin,
            },
            request=self.request,
        )
        instance.delete()
