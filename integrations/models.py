"""
Integrations app models - Integration Logs, API Activity
"""
from django.db import models
from services.models import Department


class IntegrationLog(models.Model):
    """Log of every API call between departmental systems."""
    METHOD_CHOICES = [
        ('GET', 'GET'),
        ('POST', 'POST'),
        ('PUT', 'PUT'),
        ('PATCH', 'PATCH'),
        ('DELETE', 'DELETE'),
    ]

    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='integration_logs'
    )
    source_system = models.CharField(max_length=100, default='e-Samanvay Portal')
    target_system = models.CharField(max_length=100)
    api_endpoint = models.CharField(max_length=255)
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default='GET')
    
    # Timestamps
    request_timestamp = models.DateTimeField(auto_now_add=True)
    response_timestamp = models.DateTimeField(null=True, blank=True)
    
    # Response
    http_status_code = models.IntegerField(null=True, blank=True)
    is_success = models.BooleanField(default=False)
    response_summary = models.TextField(blank=True)
    error_details = models.TextField(blank=True)
    
    # Context
    citizen_id = models.CharField(max_length=20, blank=True, help_text='Simulated Citizen ID involved')
    request_context = models.CharField(max_length=255, blank=True, help_text='What triggered this request')

    class Meta:
        verbose_name = 'Integration Log'
        verbose_name_plural = 'Integration Logs'
        ordering = ['-request_timestamp']
        indexes = [
            models.Index(fields=['department', 'is_success']),
            models.Index(fields=['request_timestamp']),
        ]

    def __str__(self):
        status = 'OK' if self.is_success else 'FAIL'
        return f"[{status}] {self.method} {self.api_endpoint} ({self.target_system})"

    @property
    def response_time_ms(self):
        """Calculate response time in milliseconds."""
        if self.response_timestamp and self.request_timestamp:
            delta = self.response_timestamp - self.request_timestamp
            return int(delta.total_seconds() * 1000)
        return None
