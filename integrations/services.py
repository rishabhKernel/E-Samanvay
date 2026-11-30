"""
Integration Service Layer - Handles inter-department API communication.
All integrations are simulated for academic demonstration purposes.
"""
import datetime
import random
from django.utils import timezone
from .models import IntegrationLog
from services.models import Department


class IntegrationService:
    """Service layer for simulated departmental API integrations."""

    @staticmethod
    def _log_request(department_code, target_system, endpoint, method, success, response_summary, error='', citizen_id='', context=''):
        """Create an integration log entry."""
        try:
            dept = Department.objects.get(code=department_code)
        except Department.DoesNotExist:
            dept = None
        
        # Simulate response time (50-500ms)
        response_time = random.randint(50, 500)
        req_time = timezone.now()
        resp_time = req_time + datetime.timedelta(milliseconds=response_time)
        
        log = IntegrationLog.objects.create(
            department=dept,
            target_system=target_system,
            api_endpoint=endpoint,
            method=method,
            request_timestamp=req_time,
            response_timestamp=resp_time,
            http_status_code=200 if success else random.choice([500, 503, 404]),
            is_success=success,
            response_summary=response_summary,
            error_details=error,
            citizen_id=citizen_id,
            request_context=context,
        )
        return log

    @staticmethod
    def verify_citizen_identity(citizen_id, context=''):
        """Simulate identity verification via shared citizen registry."""
        from accounts.models import CitizenProfile
        
        try:
            profile = CitizenProfile.objects.select_related('user').get(citizen_id=citizen_id)
            response = f"Identity verified: {profile.user.get_full_name()} | Citizen ID: {citizen_id} | Status: VERIFIED | Registry: Shared Citizen Registry v2.1"
            IntegrationService._log_request(
                department_code='PORTAL',
                target_system='Shared Citizen Registry',
                endpoint=f'/api/verify-identity/{citizen_id}/',
                method='GET',
                success=True,
                response_summary=response,
                citizen_id=citizen_id,
                context=context,
            )
            return {'verified': True, 'citizen_id': citizen_id, 'name': profile.user.get_full_name()}
        except CitizenProfile.DoesNotExist:
            IntegrationService._log_request(
                department_code='PORTAL',
                target_system='Shared Citizen Registry',
                endpoint=f'/api/verify-identity/{citizen_id}/',
                method='GET',
                success=False,
                response_summary='',
                error=f'Citizen ID {citizen_id} not found in registry.',
                citizen_id=citizen_id,
                context=context,
            )
            return {'verified': False, 'error': 'Citizen not found'}

    @staticmethod
    def verify_citizen_income(citizen_id, context=''):
        """Simulate income verification via Revenue Department API."""
        # Simulate: randomly generate income bracket for demonstration
        income_brackets = ['Below 1 Lakh', '1-3 Lakhs', '3-6 Lakhs', '6-10 Lakhs', 'Above 10 Lakhs']
        verified_income = random.choice(income_brackets[:3])  # Keep low for scholarship eligibility
        
        response = f"Income verified | Citizen: {citizen_id} | Annual Income Bracket: {verified_income} | Verification Source: Revenue Department Simulated API | Status: ELIGIBLE"
        
        IntegrationService._log_request(
            department_code='REV',
            target_system='Revenue Department API',
            endpoint=f'/api/verify-income/{citizen_id}/',
            method='GET',
            success=True,
            response_summary=response,
            citizen_id=citizen_id,
            context=context,
        )
        return {'verified': True, 'income_bracket': verified_income, 'eligible': True}

    @staticmethod
    def test_department_connection(department):
        """Test connectivity to a simulated department API."""
        endpoint_map = {
            'EDU': '/api/dept/education/',
            'REV': '/api/dept/revenue/',
            'HEALTH': '/api/dept/health/',
            'EMP': '/api/dept/employment/',
            'SW': '/api/dept/social-welfare/',
        }
        
        endpoint = endpoint_map.get(department.code, '/api/dept/unknown/')
        
        # Simulate occasional failure for realism
        success = random.random() > 0.1  # 90% success rate
        
        if success:
            response = f"Connection OK | Department: {department.name} | API Version: 1.0 | Records: {random.randint(100, 10000)} | Last Updated: {timezone.now().strftime('%Y-%m-%d %H:%M')}"
            error = ''
        else:
            response = ''
            error = f'Connection timeout after 5000ms | Target: {department.name} API | Retry recommended'
        
        log = IntegrationService._log_request(
            department_code=department.code,
            target_system=f'{department.name} Departmental System',
            endpoint=endpoint,
            method='GET',
            success=success,
            response_summary=response,
            error=error,
            context=f'Manual test from Integration Dashboard',
        )
        return {
            'success': success,
            'department': department.name,
            'endpoint': endpoint,
            'response': response if success else error,
            'log_id': log.id,
        }
