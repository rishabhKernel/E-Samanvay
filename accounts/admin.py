"""Accounts app admin registration."""
from django.contrib import admin
from .models import CitizenProfile, Notification


@admin.register(CitizenProfile)
class CitizenProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'citizen_id', 'role', 'phone', 'is_verified', 'created_at']
    list_filter = ['role', 'is_verified']
    search_fields = ['user__username', 'user__email', 'citizen_id', 'phone']
    readonly_fields = ['citizen_id', 'created_at', 'updated_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read']
    search_fields = ['user__username', 'title']
