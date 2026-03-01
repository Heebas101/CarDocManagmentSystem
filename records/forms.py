import re

from django import forms

from .models import VehicleRecord

VIN_PATTERN = re.compile(r'^[A-HJ-NPR-Z0-9]{17}$')


class VehicleRecordForm(forms.ModelForm):
    """
    Form for creating and editing a VehicleRecord.
    Used by both Create and Update views (admin only).
    """

    class Meta:
        model = VehicleRecord
        fields = [
            # Customer
            'customer_first_name',
            'customer_last_name',
            'customer_id_number',
            'customer_phone',
            'customer_address',
            # Vehicle
            'vehicle_make',
            'vehicle_model',
            'vehicle_year',
            'vehicle_color',
            'vehicle_vin',
            'vehicle_registration_number',
            'vehicle_engine_number',
            'vehicle_mileage',
        ]
        widgets = {
            'customer_first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'customer_last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'customer_id_number': forms.TextInput(attrs={'class': 'form-control'}),
            'customer_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+27821234567',
            }),
            'customer_address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
            }),
            'vehicle_make': forms.TextInput(attrs={'class': 'form-control'}),
            'vehicle_model': forms.TextInput(attrs={'class': 'form-control'}),
            'vehicle_year': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1900,
                'max': 2100,
            }),
            'vehicle_color': forms.TextInput(attrs={'class': 'form-control'}),
            'vehicle_vin': forms.TextInput(attrs={
                'class': 'form-control text-uppercase',
                'maxlength': 17,
                'placeholder': '17-character VIN',
            }),
            'vehicle_registration_number': forms.TextInput(attrs={'class': 'form-control text-uppercase'}),
            'vehicle_engine_number': forms.TextInput(attrs={'class': 'form-control'}),
            'vehicle_mileage': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
        }

    def clean_vehicle_vin(self):
        vin = self.cleaned_data.get('vehicle_vin', '').strip().upper()
        if vin and not VIN_PATTERN.match(vin):
            raise forms.ValidationError(
                'VIN must be exactly 17 characters using only '
                'letters A–H, J–N, P–R, S–Z and digits 0–9 '
                '(I, O and Q are not valid VIN characters).'
            )
        # Uniqueness check (exclude current instance on update)
        qs = VehicleRecord.objects.filter(vehicle_vin=vin)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('A record with this VIN already exists.')
        return vin

    def clean_vehicle_registration_number(self):
        reg = self.cleaned_data.get('vehicle_registration_number', '').strip().upper()
        return reg

    def clean_vehicle_mileage(self):
        mileage = self.cleaned_data.get('vehicle_mileage')
        if mileage is not None and mileage < 0:
            raise forms.ValidationError('Mileage cannot be negative.')
        return mileage

