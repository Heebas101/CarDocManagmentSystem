from django.contrib import admin
from .models import DocumentTemplate, GeneratedDocument


@admin.register(DocumentTemplate)
class DocumentTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'template_file', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(GeneratedDocument)
class GeneratedDocumentAdmin(admin.ModelAdmin):
    list_display = ('template', 'record', 'generated_by', 'generated_at')
    list_filter = ('template',)
    search_fields = ('record__reference_number', 'generated_by__username')
    readonly_fields = ('record', 'template', 'generated_by', 'additional_data', 'file_path', 'generated_at')
    ordering = ('-generated_at',)

    def has_add_permission(self, request):
        return False  # Documents are created through the app, not admin
