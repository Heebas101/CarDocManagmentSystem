from rest_framework import serializers
from .models import DocumentTemplate, GeneratedDocument


class DocumentTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentTemplate
        fields = [
            'id', 'name', 'description', 'template_file',
            'required_fields', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class GeneratedDocumentSerializer(serializers.ModelSerializer):
    record_reference = serializers.CharField(source='record.reference_number', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    generated_by_username = serializers.CharField(source='generated_by.username', read_only=True)

    class Meta:
        model = GeneratedDocument
        fields = [
            'id', 'record_reference', 'template_name',
            'generated_by_username', 'additional_data',
            'file_path', 'generated_at',
        ]
        read_only_fields = fields
