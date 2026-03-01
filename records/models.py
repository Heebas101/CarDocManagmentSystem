from django.db import models
from django.conf import settings


class VehicleRecord(models.Model):
    """
    Core model representing a vehicle and its associated customer.
    Each record has a unique auto-generated reference number (UA1, UA2, ...).
    Records can be created and edited by Admins only.
    Both Admins and General Users can view records.
    """

    # ------------------------------------------------------------------
    # Reference Number — auto-generated via pre_save signal in signals.py
    # editable=False ensures Django admin and forms never expose this field
    # ------------------------------------------------------------------
    reference_number = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        db_index=True,
    )

    # ------------------------------------------------------------------
    # Customer Information
    # ------------------------------------------------------------------
    customer_first_name = models.CharField(max_length=100)
    customer_last_name = models.CharField(max_length=100)
    customer_id_number = models.CharField(
        max_length=50,
        help_text='National ID or passport number',
    )
    customer_phone = models.CharField(max_length=20)
    customer_address = models.TextField()

    # ------------------------------------------------------------------
    # Vehicle Information
    # ------------------------------------------------------------------
    vehicle_make = models.CharField(max_length=100, help_text='e.g. Toyota')
    vehicle_model = models.CharField(max_length=100, help_text='e.g. Corolla')
    vehicle_year = models.PositiveIntegerField(help_text='4-digit year, e.g. 2023')
    vehicle_color = models.CharField(max_length=50)
    vehicle_vin = models.CharField(
        max_length=17,
        unique=True,
        help_text='17-character Vehicle Identification Number',
    )
    vehicle_registration_number = models.CharField(max_length=20)
    vehicle_engine_number = models.CharField(max_length=50)
    vehicle_mileage = models.PositiveIntegerField(help_text='Mileage in kilometres')

    # ------------------------------------------------------------------
    # Metadata
    # ------------------------------------------------------------------
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,   # Never delete a user who has created records
        related_name='created_records',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'records_vehiclerecord'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer_last_name']),
            models.Index(fields=['vehicle_registration_number']),
        ]

    def __str__(self):
        return f"{self.reference_number} — {self.vehicle_make} {self.vehicle_model}"

    @property
    def customer_full_name(self):
        return f"{self.customer_first_name} {self.customer_last_name}"
