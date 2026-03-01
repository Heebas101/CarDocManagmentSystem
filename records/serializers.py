from rest_framework import serializers
from .models import VehicleRecord


class VehicleRecordSerializer(serializers.ModelSerializer):
    customer_full_name = serializers.CharField(read_only=True)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = VehicleRecord
        fields = [
            'id',
            'reference_number',
            # Customer
            'customer_first_name', 'customer_last_name', 'customer_full_name',
            'customer_id_number', 'customer_phone', 'customer_address',
            # Vehicle
            'vehicle_make', 'vehicle_model', 'vehicle_year', 'vehicle_color',
            'vehicle_vin', 'vehicle_registration_number',
            'vehicle_engine_number', 'vehicle_mileage',
            # Meta
            'created_by_username', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'reference_number', 'created_by_username', 'created_at', 'updated_at']

    def validate_vehicle_vin(self, value):
        import re
        value = value.strip().upper()
        if not re.match(r'^[A-HJ-NPR-Z0-9]{17}$', value):
            raise serializers.ValidationError(
                'VIN must be exactly 17 characters (letters A-H, J-N, P-R, S-Z and digits 0-9).'
            )
        # Uniqueness check (exclude current instance on update)
        qs = VehicleRecord.objects.filter(vehicle_vin=value)
        instance = self.instance
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise serializers.ValidationError('A record with this VIN already exists.')
        return value

    def create(self, validated_data):
        # created_by is injected by the view via perform_create
        return super().create(validated_data)
