"""Integrations app URL configuration."""
from django.urls import path
from . import views, api_views

urlpatterns = [
    # Integration dashboard
    path('integration-dashboard/', views.integration_dashboard, name='integration_dashboard'),
    path('integration-dashboard/test/<int:department_id>/', views.test_integration, name='test_integration'),
    
    # REST API endpoints
    path('api/citizens/', api_views.CitizenListAPIView.as_view(), name='api_citizens'),
    path('api/departments/', api_views.DepartmentListAPIView.as_view(), name='api_departments'),
    path('api/verify-identity/<str:citizen_id>/', api_views.verify_identity, name='api_verify_identity'),
    path('api/verify-income/<str:citizen_id>/', api_views.verify_income, name='api_verify_income'),
    path('api/applications/', api_views.ApplicationListAPIView.as_view(), name='api_applications'),
    path('api/integration-logs/', api_views.IntegrationLogListAPIView.as_view(), name='api_integration_logs'),
    path('api/test-integration/<int:department_id>/', api_views.test_department_integration, name='api_test_integration'),
    
    # Simulated departmental APIs
    path('api/dept/education/', api_views.education_department_api, name='api_education'),
    path('api/dept/revenue/', api_views.revenue_department_api, name='api_revenue'),
    path('api/dept/health/', api_views.health_department_api, name='api_health'),
    path('api/dept/employment/', api_views.employment_department_api, name='api_employment'),
    path('api/dept/social-welfare/', api_views.social_welfare_department_api, name='api_social_welfare'),
]
