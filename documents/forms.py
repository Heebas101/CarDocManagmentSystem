from django import forms

from .models import DocumentTemplate


class DocumentTemplateForm(forms.ModelForm):
    """Admin form to create or edit a document template."""

    class Meta:
        model = DocumentTemplate
        fields = ['name', 'description', 'template_file', 'required_fields', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'template_file': forms.TextInput(attrs={
                'class': 'form-control font-monospace',
                'placeholder': 'e.g. sale_agreement.html',
            }),
            'required_fields': forms.Textarea(attrs={
                'class': 'form-control font-monospace',
                'rows': 10,
                'placeholder': '[\n  {"name": "field_name", "label": "Display Label", "type": "text", "required": true}\n]',
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_required_fields(self):
        """Validate that required_fields is a list of valid field definitions."""
        import json
        data = self.cleaned_data.get('required_fields')
        # Django JSONField returns the parsed value already
        if not isinstance(data, list):
            raise forms.ValidationError('required_fields must be a JSON array.')
        allowed_types = {'text', 'textarea', 'number', 'date', 'select', 'email'}
        for i, field_def in enumerate(data):
            if not isinstance(field_def, dict):
                raise forms.ValidationError(f'Item {i} must be a JSON object.')
            if 'name' not in field_def:
                raise forms.ValidationError(f'Item {i} is missing "name".')
            if 'label' not in field_def:
                raise forms.ValidationError(f'Item {i} is missing "label".')
            field_type = field_def.get('type', 'text')
            if field_type not in allowed_types:
                raise forms.ValidationError(
                    f'Item {i}: unsupported type "{field_type}". '
                    f'Allowed: {", ".join(sorted(allowed_types))}'
                )
            if field_type == 'select' and 'options' not in field_def:
                raise forms.ValidationError(f'Item {i}: "select" type requires an "options" list.')
        return data


def build_dynamic_form(required_fields: list, data=None):
    """
    Dynamically construct a Django Form from a DocumentTemplate's required_fields list.
    Returns an unbound or bound Form instance.
    """
    field_dict = {}
    for field_def in required_fields:
        name = field_def['name']
        label = field_def.get('label', name)
        required = field_def.get('required', True)
        field_type = field_def.get('type', 'text')

        if field_type == 'text':
            field = forms.CharField(
                label=label,
                required=required,
                widget=forms.TextInput(attrs={'class': 'form-control'}),
            )
        elif field_type == 'textarea':
            field = forms.CharField(
                label=label,
                required=required,
                widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            )
        elif field_type == 'number':
            field = forms.DecimalField(
                label=label,
                required=required,
                widget=forms.NumberInput(attrs={'class': 'form-control'}),
            )
        elif field_type == 'date':
            field = forms.DateField(
                label=label,
                required=required,
                widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            )
        elif field_type == 'email':
            field = forms.EmailField(
                label=label,
                required=required,
                widget=forms.EmailInput(attrs={'class': 'form-control'}),
            )
        elif field_type == 'select':
            options = field_def.get('options', [])
            choices = [('', '— Select —')] + [(opt, opt) for opt in options]
            field = forms.ChoiceField(
                label=label,
                required=required,
                choices=choices,
                widget=forms.Select(attrs={'class': 'form-select'}),
            )
        else:
            field = forms.CharField(
                label=label,
                required=required,
                widget=forms.TextInput(attrs={'class': 'form-control'}),
            )

        field_dict[name] = field

    DynamicForm = type('DynamicDocumentForm', (forms.BaseForm,), {'base_fields': field_dict})
    return DynamicForm(data=data)
