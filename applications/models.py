"""
Applications app models - Citizen Applications, Status History
"""
import uuid
from django.db import models
from django.contrib.auth.models import User
from services.models import GovernmentService


class Application(models.Model):
    """Citizen application for a government service."""
    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('verification_pending', 'Verification Pending'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    reference_number = models.CharField(max_length=30, unique=True, editable=False)
    citizen = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    service = models.ForeignKey(GovernmentService, on_delete=models.CASCADE, related_name='applications')
    
    # Application data stored as JSON
    form_data = models.JSONField(default=dict, help_text='Dynamic form data submitted by citizen')
    
    # Document upload
    document = models.FileField(upload_to='applications/documents/', null=True, blank=True)
    document_name = models.CharField(max_length=255, blank=True)
    
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='submitted')
    department_remarks = models.TextField(blank=True)
    processed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='processed_applications'
    )
    
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Application'
        verbose_name_plural = 'Applications'
        ordering = ['-submitted_at']
        indexes = [
            models.Index(fields=['citizen', 'status']),
            models.Index(fields=['reference_number']),
            models.Index(fields=['service']),
        ]

    def __str__(self):
        return f"APP-{self.reference_number} ({self.service.name})"

    def save(self, *args, **kwargs):
        if not self.reference_number:
            self.reference_number = self._generate_reference()
        super().save(*args, **kwargs)

    def _generate_reference(self):
        """Generate a unique application reference number."""
        date_part = __import__('datetime').datetime.now().strftime('%Y%m%d')
        unique_part = uuid.uuid4().hex[:6].upper()
        return f"{date_part}-{unique_part}"

    def get_status_display_class(self):
        """Return Bootstrap badge class for the status."""
        mapping = {
            'submitted': 'bg-info',
            'verification_pending': 'bg-warning text-dark',
            'under_review': 'bg-primary',
            'approved': 'bg-success',
            'rejected': 'bg-danger',
        }
        return mapping.get(self.status, 'bg-secondary')

    def get_timeline_steps(self):
        """Return timeline steps with completion status."""
        steps = [
            {'key': 'submitted', 'label': 'Application Submitted', 'icon': 'bi-send-check'},
            {'key': 'verification_pending', 'label': 'Identity Verification', 'icon': 'bi-shield-check'},
            {'key': 'under_review', 'label': 'Department Review', 'icon': 'bi-eye'},
            {'key': 'approved', 'label': 'Final Decision', 'icon': 'bi-award'},
        ]
        
        status_order = ['submitted', 'verification_pending', 'under_review', 'approved', 'rejected']
        current_index = status_order.index(self.status) if self.status in status_order else 0
        
        for i, step in enumerate(steps):
            if self.status == 'rejected' and step['key'] == 'approved':
                step['status'] = 'rejected'
            elif i <= current_index:
                step['status'] = 'completed'
            else:
                step['status'] = 'pending'
        
        return steps


class ApplicationStatusHistory(models.Model):
    """Tracks every status change for an application."""
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='status_history')
    previous_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30)
    remarks = models.TextField(blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='status_updates')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Application Status History'
        verbose_name_plural = 'Application Status Histories'
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.application.reference_number}: {self.previous_status} → {self.new_status}"
