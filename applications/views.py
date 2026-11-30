"""Applications app views - my applications, details, admin dashboard."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from django.db import transaction
from django.views.decorators.http import require_POST

from .models import Application, ApplicationStatusHistory
from accounts.models import CitizenProfile, Notification
from services.models import Department, GovernmentService


def _get_unread_count(user):
    return Notification.objects.filter(user=user, is_read=False).count()


def _require_official_or_admin(user):
    """Return True if user is official or admin."""
    try:
        return user.citizen_profile.role in ('official', 'admin')
    except Exception:
        return user.is_staff or user.is_superuser


@login_required
def my_applications(request):
    """List all applications for the current citizen."""
    user = request.user
    
    applications = Application.objects.filter(citizen=user).select_related(
        'service', 'service__department'
    ).order_by('-submitted_at')
    
    # Filters
    status_filter = request.GET.get('status', '')
    dept_filter = request.GET.get('department', '')
    query = request.GET.get('q', '')
    
    if status_filter:
        applications = applications.filter(status=status_filter)
    if dept_filter:
        applications = applications.filter(service__department__code=dept_filter)
    if query:
        applications = applications.filter(
            Q(reference_number__icontains=query) |
            Q(service__name__icontains=query)
        )
    
    departments = Department.objects.filter(is_active=True)
    
    context = {
        'profile': getattr(user, 'citizen_profile', None),
        'applications': applications,
        'departments': departments,
        'status_filter': status_filter,
        'dept_filter': dept_filter,
        'query': query,
        'status_choices': Application.STATUS_CHOICES,
        'unread_count': _get_unread_count(user),
        'page_title': 'My Applications',
    }
    return render(request, 'applications/my_applications.html', context)


@login_required
def application_detail(request, application_id):
    """Detailed view of a specific application."""
    user = request.user
    
    # Citizens can only see their own; officials/admins see all
    if _require_official_or_admin(user):
        application = get_object_or_404(Application, id=application_id)
    else:
        application = get_object_or_404(Application, id=application_id, citizen=user)
    
    status_history = application.status_history.select_related('updated_by').order_by('timestamp')
    timeline = application.get_timeline_steps()
    
    # Match history to timeline
    history_map = {}
    for h in status_history:
        history_map[h.new_status] = h
    
    context = {
        'profile': getattr(user, 'citizen_profile', None),
        'application': application,
        'status_history': status_history,
        'timeline': timeline,
        'history_map': history_map,
        'unread_count': _get_unread_count(user),
        'page_title': f'Application {application.reference_number}',
    }
    return render(request, 'applications/application_detail.html', context)


@login_required
def admin_dashboard(request):
    """Admin / Department Official Dashboard."""
    user = request.user
    
    # Access control
    if not _require_official_or_admin(user):
        messages.error(request, 'Access denied. You do not have permission to view this page.')
        return redirect('citizen_dashboard')
    
    try:
        profile = user.citizen_profile
    except CitizenProfile.DoesNotExist:
        profile = None
    
    # Base queryset
    if profile and profile.role == 'official' and profile.department:
        # Officials see only their department's applications
        base_qs = Application.objects.filter(service__department=profile.department)
    else:
        # Admin sees all
        base_qs = Application.objects.all()
    
    base_qs = base_qs.select_related('citizen', 'service', 'service__department')
    
    # Statistics
    total_citizens = CitizenProfile.objects.filter(role='citizen').count()
    total_apps = base_qs.count()
    pending_apps = base_qs.filter(status__in=['submitted', 'verification_pending', 'under_review']).count()
    approved_apps = base_qs.filter(status='approved').count()
    rejected_apps = base_qs.filter(status='rejected').count()
    
    # Department-wise stats
    dept_stats = Department.objects.filter(is_active=True).annotate(
        app_count=Count('services__applications'),
        approved_count=Count('services__applications', filter=Q(services__applications__status='approved')),
    )
    
    # Filters
    status_filter = request.GET.get('status', '')
    dept_filter = request.GET.get('department', '')
    query = request.GET.get('q', '')
    
    applications = base_qs.order_by('-submitted_at')
    if status_filter:
        applications = applications.filter(status=status_filter)
    if dept_filter:
        applications = applications.filter(service__department__code=dept_filter)
    if query:
        applications = applications.filter(
            Q(reference_number__icontains=query) |
            Q(citizen__username__icontains=query) |
            Q(citizen__first_name__icontains=query) |
            Q(service__name__icontains=query)
        )
    
    # Recent applications for overview
    recent_apps = base_qs.order_by('-submitted_at')[:10]
    
    from integrations.models import IntegrationLog
    recent_integrations = IntegrationLog.objects.select_related('department').order_by('-request_timestamp')[:5]
    
    departments = Department.objects.filter(is_active=True)
    
    context = {
        'profile': profile,
        'total_citizens': total_citizens,
        'total_apps': total_apps,
        'pending_apps': pending_apps,
        'approved_apps': approved_apps,
        'rejected_apps': rejected_apps,
        'dept_stats': dept_stats,
        'applications': applications,
        'recent_apps': recent_apps,
        'recent_integrations': recent_integrations,
        'departments': departments,
        'status_filter': status_filter,
        'dept_filter': dept_filter,
        'query': query,
        'status_choices': Application.STATUS_CHOICES,
        'unread_count': _get_unread_count(user),
        'page_title': 'Admin Dashboard',
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
def process_application(request, application_id):
    """Approve or reject an application (officials/admins only)."""
    user = request.user
    
    if not _require_official_or_admin(user):
        messages.error(request, 'Access denied.')
        return redirect('citizen_dashboard')
    
    application = get_object_or_404(Application, id=application_id)
    
    # Official can only process their department's applications
    try:
        profile = user.citizen_profile
        if profile.role == 'official' and profile.department:
            if application.service.department != profile.department:
                messages.error(request, 'You can only process applications for your department.')
                return redirect('admin_dashboard')
    except CitizenProfile.DoesNotExist:
        pass
    
    if request.method == 'POST':
        action = request.POST.get('action')
        remarks = request.POST.get('remarks', '').strip()
        
        if action not in ('approve', 'reject', 'review'):
            messages.error(request, 'Invalid action.')
            return redirect('admin_dashboard')
        
        status_map = {
            'approve': 'approved',
            'reject': 'rejected',
            'review': 'under_review',
        }
        
        old_status = application.status
        new_status = status_map[action]
        
        with transaction.atomic():
            application.status = new_status
            application.department_remarks = remarks
            application.processed_by = user
            application.save()
            
            ApplicationStatusHistory.objects.create(
                application=application,
                previous_status=old_status,
                new_status=new_status,
                remarks=remarks or f'Status updated to {new_status} by official.',
                updated_by=user,
            )
            
            # Notify citizen
            notif_type = 'success' if new_status == 'approved' else ('error' if new_status == 'rejected' else 'info')
            Notification.objects.create(
                user=application.citizen,
                title=f'Application {new_status.title()}: {application.reference_number}',
                message=f'Your application for {application.service.name} has been {new_status}. {remarks}',
                notification_type=notif_type,
                related_application_id=application.id,
            )
        
        messages.success(request, f'Application {application.reference_number} has been {new_status}.')
        return redirect('admin_dashboard')
    
    context = {
        'profile': getattr(user, 'citizen_profile', None),
        'application': application,
        'status_history': application.status_history.order_by('timestamp'),
        'unread_count': _get_unread_count(user),
        'page_title': f'Process Application {application.reference_number}',
    }
    return render(request, 'applications/process_application.html', context)
