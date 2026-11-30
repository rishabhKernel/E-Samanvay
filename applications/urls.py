"""Applications app URL configuration."""
from django.urls import path
from . import views

urlpatterns = [
    path('my-applications/', views.my_applications, name='my_applications'),
    path('application/<int:application_id>/', views.application_detail, name='application_detail'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/application/<int:application_id>/process/', views.process_application, name='process_application'),
]
