"""
Services app models - Departments, Government Services
"""
from django.db import models


class Department(models.Model):
    """Government department model."""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='bi-building', help_text='Bootstrap Icons class')
    color = models.CharField(max_length=7, default='#234B70', help_text='Hex color for department')
    api_endpoint = models.CharField(max_length=255, blank=True, help_text='Simulated API base URL')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'
        ordering = ['name']

    def __str__(self):
        return self.name


class GovernmentService(models.Model):
    """Individual government service offered by a department."""
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    eligibility = models.TextField(blank=True, help_text='Eligibility criteria for citizens')
    required_documents = models.TextField(blank=True, help_text='List of required documents')
    icon = models.CharField(max_length=50, default='bi-file-earmark-text')
    processing_time = models.CharField(max_length=50, default='7-14 working days')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Government Service'
        verbose_name_plural = 'Government Services'
        ordering = ['department', 'name']

    def __str__(self):
        return f"{self.name} ({self.department.name})"
