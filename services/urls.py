"""Services app URL configuration."""
from django.urls import path
from . import views

urlpatterns = [
    path('services/', views.services_list, name='services_list'),
    path('services/apply/<int:service_id>/', views.apply_service, name='apply_service'),
]
