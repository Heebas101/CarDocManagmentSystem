import os

from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views import View

from accounts.decorators import AdminRequiredMixin, LoginRequiredMixin
from accounts.models import AuditLog
from accounts.utils import log_action
from records.models import VehicleRecord

from .forms import DocumentTemplateForm, build_dynamic_form
from .models import DocumentTemplate, GeneratedDocument


def _generate_pdf(html_content: str) -> bytes:
    """Render an HTML string to PDF bytes using xhtml2pdf."""
    import io
    from xhtml2pdf import pisa
    buffer = io.BytesIO()
    result = pisa.CreatePDF(html_content, dest=buffer)
    if result.err:
        raise RuntimeError(f'xhtml2pdf error code {result.err}')
    return buffer.getvalue()


# ──────────────────────────────────────────────
# Document list (any authenticated user)
# ──────────────────────────────────────────────

class DocumentListView(LoginRequiredMixin, View):
    """List all generated documents, optionally filtered by record."""
    template_name = 'documents/document_list.html'
    paginate_by = 20

    def get(self, request):
        qs = GeneratedDocument.objects.select_related(
            'record', 'template', 'generated_by'
        ).order_by('-generated_at')

        ref_filter = request.GET.get('ref', '').strip()
        if ref_filter:
            qs = qs.filter(record__reference_number__icontains=ref_filter)

        paginator = Paginator(qs, self.paginate_by)
        page = paginator.get_page(request.GET.get('page'))
        return render(request, self.template_name, {
            'page_obj': page,
            'ref_filter': ref_filter,
        })


# ──────────────────────────────────────────────
# Document generation wizard (Admin only)
# Step 1: Select template
# Step 2: Fill in extra fields → generate PDF
# ──────────────────────────────────────────────

class DocumentSelectTemplateView(AdminRequiredMixin, View):
    """Step 1 — select which template to use for this record."""
    template_name = 'documents/select_template.html'

    def get(self, request, ref_number):
        record = get_object_or_404(VehicleRecord, reference_number=ref_number)
        templates = DocumentTemplate.objects.filter(is_active=True)
        return render(request, self.template_name, {
            'record': record,
            'templates': templates,
        })


class DocumentFormView(AdminRequiredMixin, View):
    """
    Step 2 — fill in the template-specific extra fields, then generate & save PDF.
    """
    template_name = 'documents/document_form.html'

    def _get_objects(self, ref_number, template_id):
        record = get_object_or_404(VehicleRecord, reference_number=ref_number)
        template = get_object_or_404(DocumentTemplate, pk=template_id, is_active=True)
        return record, template

    def get(self, request, ref_number, template_id):
        record, template = self._get_objects(ref_number, template_id)
        form = build_dynamic_form(template.required_fields)
        return render(request, self.template_name, {
            'record': record,
            'template': template,
            'form': form,
        })

    def post(self, request, ref_number, template_id):
        record, template = self._get_objects(ref_number, template_id)
        form = build_dynamic_form(template.required_fields, data=request.POST)

        if form.is_valid():
            additional_data = form.cleaned_data

            # Render the PDF HTML template
            pdf_template_path = f'documents/pdf_templates/{template.template_file}'
            context = {
                'record': record,
                'template': template,
                'data': additional_data,
                'generated_by': request.user,
            }
            try:
                html_content = render_to_string(pdf_template_path, context, request=request)
                pdf_bytes = _generate_pdf(html_content)
            except Exception as exc:
                messages.error(request, f'PDF generation failed: {exc}')
                return render(request, self.template_name, {
                    'record': record,
                    'template': template,
                    'form': form,
                })

            # Save PDF file under MEDIA_ROOT/generated_documents/YYYY/MM/
            import datetime, uuid
            now = datetime.datetime.now()
            rel_dir = f'generated_documents/{now.year}/{now.month:02d}'
            abs_dir = os.path.join(settings.MEDIA_ROOT, rel_dir)
            os.makedirs(abs_dir, exist_ok=True)
            filename = f'{record.reference_number}_{template_id}_{uuid.uuid4().hex[:8]}.pdf'
            abs_path = os.path.join(abs_dir, filename)
            with open(abs_path, 'wb') as fh:
                fh.write(pdf_bytes)

            # Save GeneratedDocument record
            rel_path = f'{rel_dir}/{filename}'
            doc = GeneratedDocument.objects.create(
                record=record,
                template=template,
                generated_by=request.user,
                additional_data={
                    k: str(v) for k, v in additional_data.items()
                },
                file_path=rel_path,
            )

            log_action(
                user=request.user,
                action=AuditLog.ACTION_GENERATE_DOC,
                model_name='GeneratedDocument',
                object_id=doc.pk,
                details={
                    'reference_number': record.reference_number,
                    'template': template.name,
                },
                request=request,
            )
            messages.success(request, f'Document "{template.name}" generated successfully.')
            return redirect('documents:document_preview', doc_id=doc.pk)

        return render(request, self.template_name, {
            'record': record,
            'template': template,
            'form': form,
        })


# ──────────────────────────────────────────────
# Preview & Download
# ──────────────────────────────────────────────

class DocumentPreviewView(LoginRequiredMixin, View):
    """Show document metadata and a download link."""
    template_name = 'documents/document_preview.html'

    def get(self, request, doc_id):
        doc = get_object_or_404(
            GeneratedDocument.objects.select_related('record', 'template', 'generated_by'),
            pk=doc_id
        )
        return render(request, self.template_name, {'doc': doc})


class DocumentDownloadView(LoginRequiredMixin, View):
    """Stream the PDF file to the browser as a download."""

    def get(self, request, doc_id):
        doc = get_object_or_404(GeneratedDocument, pk=doc_id)
        abs_path = os.path.join(settings.MEDIA_ROOT, str(doc.file_path))
        if not os.path.exists(abs_path):
            raise Http404('The PDF file could not be found.')
        filename = os.path.basename(abs_path)
        response = FileResponse(
            open(abs_path, 'rb'),
            content_type='application/pdf',
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response


# ──────────────────────────────────────────────
# Template management (Admin only)
# ──────────────────────────────────────────────

class TemplateListView(AdminRequiredMixin, View):
    """List all document templates."""
    template_name = 'documents/template_list.html'

    def get(self, request):
        templates = DocumentTemplate.objects.all()
        return render(request, self.template_name, {'templates': templates})


class TemplateCreateView(AdminRequiredMixin, View):
    """Create a new document template."""
    template_name = 'documents/template_form.html'

    def get(self, request):
        form = DocumentTemplateForm()
        return render(request, self.template_name, {'form': form, 'action': 'Create'})

    def post(self, request):
        form = DocumentTemplateForm(request.POST)
        if form.is_valid():
            template = form.save()
            messages.success(request, f'Template "{template.name}" created.')
            return redirect('documents:template_list')
        return render(request, self.template_name, {'form': form, 'action': 'Create'})


class TemplateUpdateView(AdminRequiredMixin, View):
    """Edit an existing document template."""
    template_name = 'documents/template_form.html'

    def get(self, request, pk):
        template = get_object_or_404(DocumentTemplate, pk=pk)
        form = DocumentTemplateForm(instance=template)
        return render(request, self.template_name, {
            'form': form,
            'action': 'Edit',
            'template': template,
        })

    def post(self, request, pk):
        template = get_object_or_404(DocumentTemplate, pk=pk)
        form = DocumentTemplateForm(request.POST, instance=template)
        if form.is_valid():
            form.save()
            messages.success(request, f'Template "{template.name}" updated.')
            return redirect('documents:template_list')
        return render(request, self.template_name, {
            'form': form,
            'action': 'Edit',
            'template': template,
        })

