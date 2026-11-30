"""Services app views - directory and application forms."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import Department, GovernmentService
from accounts.models import CitizenProfile, Notification
from applications.models import Application, ApplicationStatusHistory


def services_list(request):
    """Public and authenticated service directory."""
    departments = Department.objects.filter(is_active=True).prefetch_related('services')
    services = GovernmentService.objects.filter(is_active=True).select_related('department')
    
    # Search
    query = request.GET.get('q', '')
    department_filter = request.GET.get('department', '')
    
    if query:
        services = services.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(department__name__icontains=query)
        )
    
    if department_filter:
        services = services.filter(department__code=department_filter)
    
    unread_count = 0
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    
    context = {
        'departments': departments,
        'services': services,
        'query': query,
        'department_filter': department_filter,
        'unread_count': unread_count,
        'page_title': 'Government Services',
    }
    return render(request, 'services/services_list.html', context)


@login_required
def apply_service(request, service_id):
    """Dynamic service application form."""
    service = get_object_or_404(GovernmentService, id=service_id, is_active=True)
    user = request.user
    
    try:
        profile = user.citizen_profile
    except CitizenProfile.DoesNotExist:
        profile = CitizenProfile.objects.create(user=user)
    
    # Check if citizen role
    if hasattr(profile, 'role') and profile.role not in ('citizen',):
        messages.warning(request, 'Officials cannot submit citizen applications.')
        return redirect('admin_dashboard')
    
    unread_count = Notification.objects.filter(user=user, is_read=False).count()
    
    if request.method == 'POST':
        # Validate and collect form data
        form_data = {}
        errors = []
        
        # Common fields
        applicant_name = request.POST.get('applicant_name', '').strip()
        if not applicant_name:
            errors.append('Applicant name is required.')
        form_data['applicant_name'] = applicant_name
        form_data['citizen_id'] = profile.citizen_id
        
        # Service-specific fields
        service_slug = service.slug
        
        if service_slug == 'scholarship-application':
            form_data['institution'] = request.POST.get('institution', '').strip()
            form_data['course'] = request.POST.get('course', '').strip()
            form_data['annual_income'] = request.POST.get('annual_income', '').strip()
            form_data['academic_percentage'] = request.POST.get('academic_percentage', '').strip()
            if not form_data['institution']:
                errors.append('Institution name is required.')
        
        elif service_slug in ('income-certificate', 'caste-certificate'):
            form_data['address'] = request.POST.get('address', '').strip()
            form_data['annual_income'] = request.POST.get('annual_income', '').strip()
            form_data['occupation'] = request.POST.get('occupation', '').strip()
            if service_slug == 'caste-certificate':
                form_data['caste_category'] = request.POST.get('caste_category', '').strip()
                if not form_data['caste_category']:
                    errors.append('Caste category is required.')
        
        elif service_slug == 'health-scheme-registration':
            form_data['date_of_birth'] = request.POST.get('date_of_birth', '').strip()
            form_data['address'] = request.POST.get('address', '').strip()
            form_data['health_condition'] = request.POST.get('health_condition', '').strip()
            if not form_data['date_of_birth']:
                errors.append('Date of birth is required.')
        
        elif service_slug == 'employment-registration':
            form_data['qualification'] = request.POST.get('qualification', '').strip()
            form_data['skills'] = request.POST.get('skills', '').strip()
            form_data['employment_type'] = request.POST.get('employment_type', '').strip()
            if not form_data['qualification']:
                errors.append('Educational qualification is required.')
        
        elif service_slug == 'pension-application':
            form_data['date_of_birth'] = request.POST.get('date_of_birth', '').strip()
            form_data['address'] = request.POST.get('address', '').strip()
            form_data['pension_category'] = request.POST.get('pension_category', '').strip()
            if not form_data['pension_category']:
                errors.append('Pension category is required.')
        
        # Phone
        form_data['phone'] = request.POST.get('phone', profile.phone)
        form_data['email'] = user.email
        
        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            # Handle file upload
            document = request.FILES.get('document')
            document_name = ''
            
            if document:
                allowed_types = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg']
                if document.content_type not in allowed_types:
                    messages.error(request, 'Only PDF, JPG, and PNG files are allowed.')
                    return render(request, 'services/apply_service.html', {
                        'service': service, 'profile': profile, 'unread_count': unread_count,
                        'page_title': f'Apply: {service.name}'
                    })
                if document.size > 5 * 1024 * 1024:
                    messages.error(request, 'File size must not exceed 5MB.')
                    return render(request, 'services/apply_service.html', {
                        'service': service, 'profile': profile, 'unread_count': unread_count,
                        'page_title': f'Apply: {service.name}'
                    })
                document_name = document.name
            
            # Create application
            application = Application.objects.create(
                citizen=user,
                service=service,
                form_data=form_data,
                document=document,
                document_name=document_name,
                status='submitted',
            )
            
            # Create initial status history
            ApplicationStatusHistory.objects.create(
                application=application,
                previous_status='',
                new_status='submitted',
                remarks='Application submitted by citizen.',
                updated_by=user,
            )
            
            # Create notification
            Notification.objects.create(
                user=user,
                title='Application Submitted Successfully',
                message=f'Your application for {service.name} has been submitted. Reference: {application.reference_number}',
                notification_type='success',
                related_application_id=application.id,
            )
            
            # Trigger integration if scholarship
            if service_slug == 'scholarship-application':
                _trigger_scholarship_integration(application, profile)
            
            messages.success(request, f'Application submitted successfully! Your reference number is {application.reference_number}')
            return redirect('application_detail', application_id=application.id)
    
    context = {
        'service': service,
        'profile': profile,
        'unread_count': unread_count,
        'page_title': f'Apply: {service.name}',
    }
    return render(request, 'services/apply_service.html', context)


def _trigger_scholarship_integration(application, profile):
    """Trigger API integration for scholarship applications."""
    from integrations.models import IntegrationLog
    from integrations.services import IntegrationService
    import datetime
    
    try:
        # Step 1: Identity verification
        IntegrationService.verify_citizen_identity(
            citizen_id=profile.citizen_id,
            context=f'Scholarship application {application.reference_number}'
        )
        
        # Step 2: Income verification
        IntegrationService.verify_citizen_income(
            citizen_id=profile.citizen_id,
            context=f'Scholarship eligibility check for {application.reference_number}'
        )
        
        # Update application to verification pending
        application.status = 'verification_pending'
        application.save()
        
        ApplicationStatusHistory.objects.create(
            application=application,
            previous_status='submitted',
            new_status='verification_pending',
            remarks='Automated identity and income verification triggered via integrated departmental APIs.',
            updated_by=None,
        )
    except Exception:
        pass  # Don't block application submission if integration fails
