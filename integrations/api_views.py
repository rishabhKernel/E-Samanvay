"""
Integration REST API views - Serializers and API endpoints.
Demonstrates inter-departmental data exchange using Django REST Framework.
"""
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status, serializers
from django.utils import timezone
import random

from accounts.models import CitizenProfile
from services.models import Department, GovernmentService
from applications.models import Application
from .models import IntegrationLog
from .services import IntegrationService


# --- Serializers ---

class CitizenSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username')
    full_name = serializers.SerializerMethodField()
    email = serializers.EmailField(source='user.email')

    class Meta:
        model = CitizenProfile
        fields = ['citizen_id', 'username', 'full_name', 'email', 'phone', 'role', 'is_verified', 'created_at']

    def get_full_name(self, obj):
        return obj.user.get_full_name()


class DepartmentSerializer(serializers.ModelSerializer):
    service_count = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'description', 'api_endpoint', 'is_active', 'service_count']

    def get_service_count(self, obj):
        return obj.services.filter(is_active=True).count()


class ApplicationSerializer(serializers.ModelSerializer):
    citizen_id = serializers.CharField(source='citizen.citizen_profile.citizen_id')
    service_name = serializers.CharField(source='service.name')
    department = serializers.CharField(source='service.department.name')

    class Meta:
        model = Application
        fields = ['id', 'reference_number', 'citizen_id', 'service_name', 'department', 'status', 'submitted_at', 'updated_at']


class IntegrationLogSerializer(serializers.ModelSerializer):
    department_name = serializers.SerializerMethodField()
    response_time_ms = serializers.IntegerField(read_only=True)

    class Meta:
        model = IntegrationLog
        fields = ['id', 'department_name', 'target_system', 'api_endpoint', 'method',
                  'request_timestamp', 'http_status_code', 'is_success',
                  'response_summary', 'response_time_ms']

    def get_department_name(self, obj):
        return obj.department.name if obj.department else 'Portal'


# --- API Views ---

class CitizenListAPIView(APIView):
    """GET /api/citizens/ - List citizens (admin only)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not (request.user.is_staff or hasattr(request.user, 'citizen_profile') and request.user.citizen_profile.role in ('admin', 'official')):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        citizens = CitizenProfile.objects.filter(role='citizen').select_related('user')[:50]
        serializer = CitizenSerializer(citizens, many=True)
        return Response({
            'count': citizens.count(),
            'system': 'e-Samanvay Shared Citizen Registry',
            'citizens': serializer.data
        })


class DepartmentListAPIView(APIView):
    """GET /api/departments/ - List all departments."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        departments = Department.objects.filter(is_active=True)
        serializer = DepartmentSerializer(departments, many=True)
        return Response({
            'count': departments.count(),
            'system': 'e-Samanvay Department Registry',
            'departments': serializer.data
        })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verify_identity(request, citizen_id):
    """GET /api/verify-identity/<citizen_id>/ - Verify citizen identity."""
    result = IntegrationService.verify_citizen_identity(citizen_id, context='API call from external system')
    
    if result['verified']:
        return Response({
            'status': 'VERIFIED',
            'citizen_id': citizen_id,
            'name': result['name'],
            'registry': 'Shared Citizen Registry (Simulated)',
            'timestamp': timezone.now().isoformat(),
        })
    return Response({'status': 'NOT_FOUND', 'citizen_id': citizen_id}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verify_income(request, citizen_id):
    """GET /api/verify-income/<citizen_id>/ - Verify income via Revenue Department."""
    result = IntegrationService.verify_citizen_income(citizen_id, context='API call from external system')
    
    return Response({
        'status': 'VERIFIED',
        'citizen_id': citizen_id,
        'income_bracket': result['income_bracket'],
        'eligible_for_subsidy': result['eligible'],
        'source': 'Revenue Department API (Simulated)',
        'timestamp': timezone.now().isoformat(),
    })


class ApplicationListAPIView(APIView):
    """GET /api/applications/ - List applications."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        try:
            profile = user.citizen_profile
            if profile.role == 'citizen':
                apps = Application.objects.filter(citizen=user).select_related('service', 'service__department')
            else:
                apps = Application.objects.all().select_related('service', 'service__department')
        except Exception:
            apps = Application.objects.filter(citizen=user).select_related('service', 'service__department')
        
        serializer = ApplicationSerializer(apps[:50], many=True)
        return Response({'count': apps.count(), 'applications': serializer.data})


class IntegrationLogListAPIView(APIView):
    """GET /api/integration-logs/ - List integration logs."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        logs = IntegrationLog.objects.select_related('department').order_by('-request_timestamp')[:100]
        serializer = IntegrationLogSerializer(logs, many=True)
        return Response({
            'count': IntegrationLog.objects.count(),
            'logs': serializer.data
        })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def test_department_integration(request, department_id):
    """POST /api/test-integration/<department_id>/ - Test department API."""
    try:
        dept = Department.objects.get(id=department_id, is_active=True)
    except Department.DoesNotExist:
        return Response({'error': 'Department not found'}, status=status.HTTP_404_NOT_FOUND)
    
    result = IntegrationService.test_department_connection(dept)
    
    return Response({
        'success': result['success'],
        'department': result['department'],
        'endpoint': result['endpoint'],
        'response': result['response'],
        'timestamp': timezone.now().isoformat(),
    })


# --- Simulated Departmental APIs ---

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def education_department_api(request):
    """Simulated Education Department API endpoint."""
    return Response({
        'system': 'Education Department Management System (EDMS)',
        'version': '2.3.1',
        'status': 'operational',
        'services': ['Scholarship Management', 'Institution Registry', 'Academic Records'],
        'active_scholarships': random.randint(500, 2000),
        'registered_institutions': random.randint(200, 1500),
        'timestamp': timezone.now().isoformat(),
        'note': 'SIMULATED API - Academic demonstration only',
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def revenue_department_api(request):
    """Simulated Revenue Department API endpoint."""
    return Response({
        'system': 'Revenue Department Integrated Platform (RDIP)',
        'version': '3.1.0',
        'status': 'operational',
        'services': ['Income Verification', 'Caste Certificate', 'Property Records', 'Tax Records'],
        'processed_today': random.randint(50, 500),
        'timestamp': timezone.now().isoformat(),
        'note': 'SIMULATED API - Academic demonstration only',
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def health_department_api(request):
    """Simulated Health Department API endpoint."""
    return Response({
        'system': 'Health Department Services Portal (HDSP)',
        'version': '1.8.4',
        'status': 'operational',
        'services': ['Health Scheme Registration', 'Medical Records', 'Hospital Registry'],
        'registered_beneficiaries': random.randint(10000, 100000),
        'timestamp': timezone.now().isoformat(),
        'note': 'SIMULATED API - Academic demonstration only',
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def employment_department_api(request):
    """Simulated Employment Department API endpoint."""
    return Response({
        'system': 'Employment Exchange Management System (EEMS)',
        'version': '2.0.5',
        'status': 'operational',
        'services': ['Employment Registration', 'Job Matching', 'Skill Certification'],
        'registered_job_seekers': random.randint(5000, 50000),
        'timestamp': timezone.now().isoformat(),
        'note': 'SIMULATED API - Academic demonstration only',
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def social_welfare_department_api(request):
    """Simulated Social Welfare Department API endpoint."""
    return Response({
        'system': 'Social Welfare Benefit Management System (SWBMS)',
        'version': '2.2.0',
        'status': 'operational',
        'services': ['Pension Management', 'Disability Benefits', 'Widow Welfare'],
        'active_beneficiaries': random.randint(20000, 200000),
        'timestamp': timezone.now().isoformat(),
        'note': 'SIMULATED API - Academic demonstration only',
    })
