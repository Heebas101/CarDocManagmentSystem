from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from accounts.decorators import AdminRequiredMixin, LoginRequiredMixin
from accounts.models import AuditLog
from accounts.utils import log_action

from .forms import VehicleRecordForm
from .models import VehicleRecord


class RecordListView(LoginRequiredMixin, View):
    """
    Paginated vehicle record list.
    All authenticated users can view records.
    """
    template_name = 'records/record_list.html'
    paginate_by = 20

    def get(self, request):
        qs = VehicleRecord.objects.select_related('created_by').order_by('-created_at')

        search = request.GET.get('q', '').strip()
        if search:
            qs = (
                qs.filter(reference_number__icontains=search)
                | qs.filter(customer_first_name__icontains=search)
                | qs.filter(customer_last_name__icontains=search)
                | qs.filter(customer_id_number__icontains=search)
                | qs.filter(vehicle_vin__icontains=search)
                | qs.filter(vehicle_registration_number__icontains=search)
                | qs.filter(vehicle_make__icontains=search)
                | qs.filter(vehicle_model__icontains=search)
            )

        paginator = Paginator(qs, self.paginate_by)
        page = paginator.get_page(request.GET.get('page'))
        return render(request, self.template_name, {
            'page_obj': page,
            'search': search,
        })


class RecordDetailView(LoginRequiredMixin, View):
    """View full details of a single vehicle record."""
    template_name = 'records/record_detail.html'

    def get(self, request, ref_number):
        record = get_object_or_404(VehicleRecord, reference_number=ref_number)
        return render(request, self.template_name, {'record': record})


class RecordCreateView(AdminRequiredMixin, View):
    """Create a new vehicle record (admin only)."""
    template_name = 'records/record_form.html'

    def get(self, request):
        form = VehicleRecordForm()
        return render(request, self.template_name, {'form': form, 'action': 'Create'})

    def post(self, request):
        form = VehicleRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.created_by = request.user
            record.save()
            log_action(
                user=request.user,
                action=AuditLog.ACTION_CREATE_RECORD,
                model_name='VehicleRecord',
                object_id=record.pk,
                details={
                    'reference_number': record.reference_number,
                    'vin': record.vehicle_vin,
                    'customer': record.customer_full_name,
                },
                request=request,
            )
            messages.success(
                request,
                f'Vehicle record {record.reference_number} created successfully.'
            )
            return redirect('records:record_detail', ref_number=record.reference_number)
        return render(request, self.template_name, {'form': form, 'action': 'Create'})


class RecordEditView(AdminRequiredMixin, View):
    """Edit an existing vehicle record (admin only)."""
    template_name = 'records/record_form.html'

    def get(self, request, ref_number):
        record = get_object_or_404(VehicleRecord, reference_number=ref_number)
        form = VehicleRecordForm(instance=record)
        return render(request, self.template_name, {
            'form': form,
            'action': 'Edit',
            'record': record,
        })

    def post(self, request, ref_number):
        record = get_object_or_404(VehicleRecord, reference_number=ref_number)
        form = VehicleRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            log_action(
                user=request.user,
                action=AuditLog.ACTION_UPDATE_RECORD,
                model_name='VehicleRecord',
                object_id=record.pk,
                details={
                    'reference_number': record.reference_number,
                    'changed_fields': list(form.changed_data),
                },
                request=request,
            )
            messages.success(
                request,
                f'Record {record.reference_number} updated successfully.'
            )
            return redirect('records:record_detail', ref_number=record.reference_number)
        return render(request, self.template_name, {
            'form': form,
            'action': 'Edit',
            'record': record,
        })


class RecordDeleteView(AdminRequiredMixin, View):
    """
    Delete a vehicle record (admin only, POST only).
    GET shows a confirmation page.
    """
    template_name = 'records/record_confirm_delete.html'

    def get(self, request, ref_number):
        record = get_object_or_404(VehicleRecord, reference_number=ref_number)
        return render(request, self.template_name, {'record': record})

    def post(self, request, ref_number):
        record = get_object_or_404(VehicleRecord, reference_number=ref_number)
        ref = record.reference_number
        vin = record.vehicle_vin
        customer = record.customer_full_name
        record.delete()
        log_action(
            user=request.user,
            action=AuditLog.ACTION_DELETE_RECORD,
            model_name='VehicleRecord',
            details={
                'reference_number': ref,
                'vin': vin,
                'customer': customer,
            },
            request=request,
        )
        messages.success(request, f'Record {ref} has been permanently deleted.')
        return redirect('records:record_list')

