"""Applications app admin."""
from django.contrib import admin
from .models import Application, ApplicationStatusHistory


class StatusHistoryInline(admin.TabularInline):
    model = ApplicationStatusHistory
    extra = 0
    readonly_fields = ['timestamp']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['reference_number', 'citizen', 'service', 'status', 'submitted_at']
    list_filter = ['status', 'service__department']
    search_fields = ['reference_number', 'citizen__username']
    readonly_fields = ['reference_number', 'submitted_at']
    inlines = [StatusHistoryInline]


@admin.register(ApplicationStatusHistory)
class StatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['application', 'previous_status', 'new_status', 'updated_by', 'timestamp']
    list_filter = ['new_status']
