"""Integrations app admin."""
from django.contrib import admin
from .models import IntegrationLog


@admin.register(IntegrationLog)
class IntegrationLogAdmin(admin.ModelAdmin):
    list_display = ['department', 'target_system', 'api_endpoint', 'method', 'http_status_code', 'is_success', 'request_timestamp']
    list_filter = ['is_success', 'method', 'department']
    search_fields = ['api_endpoint', 'target_system', 'citizen_id']
    readonly_fields = ['request_timestamp', 'response_timestamp']
