"""
Accounts app models - Citizen Profile, Notifications, Roles
"""
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class CitizenProfile(models.Model):
    """Extended profile for citizen users."""
    ROLE_CHOICES = [
        ('citizen', 'Citizen'),
        ('official', 'Department Official'),
        ('admin', 'Administrator'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='citizen_profile')
    citizen_id = models.CharField(max_length=20, unique=True, editable=False)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')], blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='citizen')
    department = models.ForeignKey(
        'services.Department',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        help_text='Assigned department for officials'
    )
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Citizen Profile'
        verbose_name_plural = 'Citizen Profiles'
        indexes = [
            models.Index(fields=['citizen_id']),
            models.Index(fields=['role']),
        ]

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.citizen_id})"

    def save(self, *args, **kwargs):
        if not self.citizen_id:
            self.citizen_id = self._generate_citizen_id()
        super().save(*args, **kwargs)

    def _generate_citizen_id(self):
        """Generate a unique simulated citizen ID."""
        prefix = 'CIT'
        unique_part = uuid.uuid4().hex[:8].upper()
        return f"{prefix}-{unique_part}"

    @property
    def is_citizen(self):
        return self.role == 'citizen'

    @property
    def is_official(self):
        return self.role == 'official'

    @property
    def is_admin(self):
        return self.role == 'admin'

    def get_full_name(self):
        return self.user.get_full_name() or self.user.username


class Notification(models.Model):
    """In-app notifications for users."""
    TYPE_CHOICES = [
        ('info', 'Information'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('application', 'Application Update'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='info')
    is_read = models.BooleanField(default=False)
    related_application_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
        ]

    def __str__(self):
        return f"{self.user.username}: {self.title}"


@receiver(post_save, sender=User)
def create_citizen_profile(sender, instance, created, **kwargs):
    """Auto-create a CitizenProfile when a new User is created."""
    if created:
        CitizenProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_citizen_profile(sender, instance, **kwargs):
    """Save CitizenProfile when User is saved."""
    if hasattr(instance, 'citizen_profile'):
        instance.citizen_profile.save()
