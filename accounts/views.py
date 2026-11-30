"""Accounts app views - landing, auth, dashboard, profile, notifications."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .forms import CitizenRegistrationForm, CitizenProfileUpdateForm
from .models import CitizenProfile, Notification
from services.models import Department, GovernmentService
from applications.models import Application


def landing_page(request):
    """Public landing page."""
    if request.user.is_authenticated:
        return redirect('citizen_dashboard')
    
    departments = Department.objects.filter(is_active=True)
    services = GovernmentService.objects.filter(is_active=True).select_related('department')[:6]
    
    context = {
        'departments': departments,
        'services': services,
        'page_title': 'Welcome to e-Samanvay',
    }
    return render(request, 'landing.html', context)


def register_view(request):
    """Citizen registration."""
    if request.user.is_authenticated:
        return redirect('citizen_dashboard')
    
    if request.method == 'POST':
        form = CitizenRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Registration successful! Welcome to e-Samanvay, {user.first_name}. Please log in to continue.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CitizenRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form, 'page_title': 'Create Account'})


def login_view(request):
    """Citizen login."""
    if request.user.is_authenticated:
        return redirect('citizen_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        remember = request.POST.get('remember_me')
        
        # Allow login with email
        from django.contrib.auth.models import User as AuthUser
        if '@' in username:
            try:
                user_obj = AuthUser.objects.get(email=username)
                username = user_obj.username
            except AuthUser.DoesNotExist:
                pass
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if not remember:
                request.session.set_expiry(0)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.GET.get('next', 'citizen_dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    
    return render(request, 'accounts/login.html', {'page_title': 'Sign In'})


@login_required
def logout_view(request):
    """Logout."""
    logout(request)
    messages.info(request, 'You have been successfully logged out.')
    return redirect('landing')


@login_required
def citizen_dashboard(request):
    """Main citizen dashboard."""
    user = request.user
    
    # Check role and redirect officials
    try:
        profile = user.citizen_profile
        if profile.role in ('official', 'admin'):
            return redirect('admin_dashboard')
    except CitizenProfile.DoesNotExist:
        profile = CitizenProfile.objects.create(user=user)
    
    # Statistics from database
    total_apps = Application.objects.filter(citizen=user).count()
    pending_apps = Application.objects.filter(citizen=user, status__in=['submitted', 'verification_pending', 'under_review']).count()
    approved_apps = Application.objects.filter(citizen=user, status='approved').count()
    rejected_apps = Application.objects.filter(citizen=user, status='rejected').count()
    
    # Recent applications
    recent_apps = Application.objects.filter(citizen=user).select_related('service', 'service__department').order_by('-submitted_at')[:5]
    
    # Services
    services = GovernmentService.objects.filter(is_active=True).select_related('department')[:6]
    
    # Notifications
    notifications = Notification.objects.filter(user=user, is_read=False).order_by('-created_at')[:5]
    unread_count = Notification.objects.filter(user=user, is_read=False).count()
    
    # Chart data
    status_data = {
        'submitted': Application.objects.filter(citizen=user, status='submitted').count(),
        'verification_pending': Application.objects.filter(citizen=user, status='verification_pending').count(),
        'under_review': Application.objects.filter(citizen=user, status='under_review').count(),
        'approved': approved_apps,
        'rejected': rejected_apps,
    }
    
    context = {
        'profile': profile,
        'total_apps': total_apps,
        'pending_apps': pending_apps,
        'approved_apps': approved_apps,
        'rejected_apps': rejected_apps,
        'recent_apps': recent_apps,
        'services': services,
        'notifications': notifications,
        'unread_count': unread_count,
        'status_data': status_data,
        'page_title': 'My Dashboard',
    }
    return render(request, 'dashboard/citizen_dashboard.html', context)


@login_required
def profile_view(request):
    """View and update citizen profile."""
    user = request.user
    try:
        profile = user.citizen_profile
    except CitizenProfile.DoesNotExist:
        profile = CitizenProfile.objects.create(user=user)
    
    if request.method == 'POST':
        form = CitizenProfileUpdateForm(request.POST, instance=profile, user=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CitizenProfileUpdateForm(instance=profile, user=user)
    
    unread_count = Notification.objects.filter(user=user, is_read=False).count()
    
    context = {
        'profile': profile,
        'form': form,
        'unread_count': unread_count,
        'page_title': 'My Profile',
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def notifications_view(request):
    """View all notifications."""
    user = request.user
    notifications = Notification.objects.filter(user=user).order_by('-created_at')
    unread_count = notifications.filter(is_read=False).count()
    
    context = {
        'profile': getattr(user, 'citizen_profile', None),
        'notifications': notifications,
        'unread_count': unread_count,
        'page_title': 'Notifications',
    }
    return render(request, 'accounts/notifications.html', context)


@login_required
@require_POST
def mark_notification_read(request, notification_id):
    """Mark a single notification as read."""
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    return JsonResponse({'status': 'ok'})


@login_required
def mark_all_read(request):
    """Mark all notifications as read."""
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, 'All notifications marked as read.')
    return redirect('notifications')


def about_view(request):
    """About page."""
    return render(request, 'about.html', {'page_title': 'About e-Samanvay'})


def contact_view(request):
    """Contact page."""
    if request.method == 'POST':
        messages.success(request, 'Thank you for your message. Our citizen support team will respond shortly.')
    return render(request, 'contact.html', {'page_title': 'Contact Us'})
