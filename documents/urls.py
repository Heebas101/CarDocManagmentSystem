from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('', views.DocumentListView.as_view(), name='document_list'),
    path('generate/<str:ref_number>/', views.DocumentSelectTemplateView.as_view(), name='document_select'),
    path('generate/<str:ref_number>/<int:template_id>/', views.DocumentFormView.as_view(), name='document_form'),
    path('<int:doc_id>/preview/', views.DocumentPreviewView.as_view(), name='document_preview'),
    path('<int:doc_id>/download/', views.DocumentDownloadView.as_view(), name='document_download'),
    # Template management (Admin only)
    path('templates/', views.TemplateListView.as_view(), name='template_list'),
    path('templates/create/', views.TemplateCreateView.as_view(), name='template_create'),
    path('templates/<int:pk>/edit/', views.TemplateUpdateView.as_view(), name='template_edit'),
]
