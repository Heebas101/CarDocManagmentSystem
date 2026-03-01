"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

# ── REST API imports ──────────────────────────────────────────
from accounts.api import AuditLogListAPIView, CurrentUserAPIView, UserDetailAPIView, UserListCreateAPIView
from records.api import VehicleRecordDetailAPIView, VehicleRecordListCreateAPIView
from documents.api import (
    DocumentTemplateDetailAPIView,
    DocumentTemplateListCreateAPIView,
    GeneratedDocumentDetailAPIView,
    GeneratedDocumentListAPIView,
)

api_urlpatterns = [
    # Auth / Users
    path('me/', CurrentUserAPIView.as_view(), name='api-me'),
    path('users/', UserListCreateAPIView.as_view(), name='api-user-list'),
    path('users/<int:pk>/', UserDetailAPIView.as_view(), name='api-user-detail'),
    path('audit-log/', AuditLogListAPIView.as_view(), name='api-audit-log'),
    # Records
    path('records/', VehicleRecordListCreateAPIView.as_view(), name='api-record-list'),
    path('records/<str:reference_number>/', VehicleRecordDetailAPIView.as_view(), name='api-record-detail'),
    # Documents
    path('documents/templates/', DocumentTemplateListCreateAPIView.as_view(), name='api-template-list'),
    path('documents/templates/<int:pk>/', DocumentTemplateDetailAPIView.as_view(), name='api-template-detail'),
    path('documents/generated/', GeneratedDocumentListAPIView.as_view(), name='api-generated-list'),
    path('documents/generated/<int:pk>/', GeneratedDocumentDetailAPIView.as_view(), name='api-generated-detail'),
]

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('records/', include('records.urls', namespace='records')),
    path('documents/', include('documents.urls', namespace='documents')),
    path('api/', include(api_urlpatterns)),
    path('', RedirectView.as_view(url='/records/', permanent=False)),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler403 = 'accounts.views.error_403'
handler404 = 'accounts.views.error_404'
handler500 = 'accounts.views.error_500'
