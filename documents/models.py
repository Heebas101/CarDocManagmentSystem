from django.db import models
from django.conf import settings


class DocumentTemplate(models.Model):
    """
    Defines a type of document that can be generated (e.g. Sale Agreement).
    Admins manage templates. The required_fields JSON defines what extra
    information the user must supply when generating a document.

    required_fields format example:
    [
        {"name": "buyer_name", "label": "Buyer Full Name", "type": "text", "required": true},
        {"name": "sale_price", "label": "Sale Price", "type": "number", "required": true},
        {"name": "sale_date", "label": "Date of Sale", "type": "date", "required": true},
        {"name": "payment_method", "label": "Payment Method", "type": "select",
         "options": ["Cash", "Bank Transfer", "Cheque"], "required": true}
    ]

    Supported field types: text, textarea, number, date, select, email
    """

    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    template_file = models.CharField(
        max_length=255,
        help_text='Filename within documents/templates/documents/pdf_templates/ (e.g. sale_agreement.html)',
    )
    required_fields = models.JSONField(
        default=list,
        help_text='List of additional field definitions required when generating this document',
    )
    is_active = models.BooleanField(
        default=True,
        help_text='Inactive templates will not appear in the generation flow',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'documents_documenttemplate'
        ordering = ['name']

    def __str__(self):
        return self.name


class GeneratedDocument(models.Model):
    """
    A record of every PDF document that has been generated.
    Stores the record it was generated from, the template used,
    the additional data entered, and the path to the saved PDF.
    """

    record = models.ForeignKey(
        'records.VehicleRecord',
        on_delete=models.CASCADE,       # Deleting a record removes its documents
        related_name='generated_documents',
    )
    template = models.ForeignKey(
        DocumentTemplate,
        on_delete=models.PROTECT,       # Never delete a template that has been used
        related_name='generated_documents',
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='generated_documents',
    )
    additional_data = models.JSONField(
        default=dict,
        help_text='Extra data entered during document generation (buyer info, sale price, etc.)',
    )
    file_path = models.FileField(
        upload_to='generated_documents/%Y/%m/',
        help_text='Path to the generated PDF file within MEDIA_ROOT',
    )
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'documents_generateddocument'
        ordering = ['-generated_at']

    def __str__(self):
        return f"{self.template.name} for {self.record.reference_number}"
