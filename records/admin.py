from django.contrib import admin
from .models import VehicleRecord


@admin.register(VehicleRecord)
class VehicleRecordAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'customer_full_name', 'vehicle_make', 'vehicle_model', 'vehicle_year', 'created_at')
    list_filter = ('vehicle_make', 'vehicle_year')
    search_fields = ('reference_number', 'customer_first_name', 'customer_last_name', 'vehicle_vin')
    readonly_fields = ('reference_number', 'created_by', 'created_at', 'updated_at')
    ordering = ('-created_at',)
    fieldsets = (
        ('Reference', {'fields': ('reference_number',)}),
        ('Customer Information', {
            'fields': ('customer_first_name', 'customer_last_name', 'customer_id_number', 'customer_phone', 'customer_address')
        }),
        ('Vehicle Information', {
            'fields': ('vehicle_make', 'vehicle_model', 'vehicle_year', 'vehicle_color', 'vehicle_vin', 'vehicle_registration_number', 'vehicle_engine_number', 'vehicle_mileage')
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
