from django.urls import path
from . import views

app_name = 'records'

urlpatterns = [
    path('', views.RecordListView.as_view(), name='record_list'),
    path('create/', views.RecordCreateView.as_view(), name='record_create'),
    path('<str:ref_number>/', views.RecordDetailView.as_view(), name='record_detail'),
    path('<str:ref_number>/edit/', views.RecordEditView.as_view(), name='record_edit'),
    path('<str:ref_number>/delete/', views.RecordDeleteView.as_view(), name='record_delete'),
]
