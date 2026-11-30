"""Integration app views - Integration Dashboard."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Q
from django.views.decorators.http import require_POST

from .models import IntegrationLog
from .services import IntegrationService
from services.models import Department
from accounts.models import Notification


@login_required
def integration_dashboard(request):
    """Integration monitoring dashboard."""
    user = request.user
    
    departments = Department.objects.filter(is_active=True).annotate(
        total_requests=Count('integration_logs'),
        successful_requests=Count('integration_logs', filter=Q(integration_logs__is_success=True)),
        failed_requests=Count('integration_logs', filter=Q(integration_logs__is_success=False)),
    )
    
    # Overall stats
    total_logs = IntegrationLog.objects.count()
    success_logs = IntegrationLog.objects.filter(is_success=True).count()
    failed_logs = IntegrationLog.objects.filter(is_success=False).count()
    success_rate = round((success_logs / total_logs * 100) if total_logs else 0, 1)
    
    # Recent logs
    recent_logs = IntegrationLog.objects.select_related('department').order_by('-request_timestamp')[:20]
    
    # Department connection statuses
    dept_statuses = []
    for dept in departments:
        last_log = IntegrationLog.objects.filter(department=dept).order_by('-request_timestamp').first()
        if last_log:
            status = 'connected' if last_log.is_success else 'warning'
        else:
            status = 'disconnected'
        
        dept_statuses.append({
            'department': dept,
            'status': status,
            'last_sync': last_log.request_timestamp if last_log else None,
            'total_requests': dept.total_requests,
            'success_rate': round(
                dept.successful_requests / dept.total_requests * 100 if dept.total_requests else 0, 1
            ),
        })
    
    unread_count = Notification.objects.filter(user=user, is_read=False).count()
    
    context = {
        'profile': getattr(user, 'citizen_profile', None),
        'dept_statuses': dept_statuses,
        'total_logs': total_logs,
        'success_logs': success_logs,
        'failed_logs': failed_logs,
        'success_rate': success_rate,
        'recent_logs': recent_logs,
        'unread_count': unread_count,
        'page_title': 'Integration Dashboard',
    }
    return render(request, 'integrations/integration_dashboard.html', context)


@login_required
def test_integration(request, department_id):
    """Test integration with a specific department (AJAX)."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    department = get_object_or_404(Department, id=department_id, is_active=True)
    result = IntegrationService.test_department_connection(department)
    
    return JsonResponse({
        'success': result['success'],
        'department': result['department'],
        'endpoint': result['endpoint'],
        'response': result['response'],
        'log_id': result['log_id'],
    })
