"""
Management command: seed_demo_data
Creates sample departments, services, users, and applications for demonstration.
Run: python manage.py seed_demo_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify
import random
import datetime


class Command(BaseCommand):
    help = 'Seeds the database with demo departments, services, users, and applications'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Starting demo data seeding...'))
        
        self._create_departments()
        self._create_services()
        self._create_users()
        self._create_applications()
        self._create_integration_logs()
        
        self.stdout.write(self.style.SUCCESS('\n✅ Demo data seeded successfully!'))
        self.stdout.write(self.style.SUCCESS('\nDemo accounts created:'))
        self.stdout.write('  Citizen:  username=citizen1  password=Demo@12345')
        self.stdout.write('  Citizen:  username=citizen2  password=Demo@12345')
        self.stdout.write('  Official: username=official1 password=Demo@12345')
        self.stdout.write('  Admin:    username=admin_demo password=Demo@12345')
        self.stdout.write('\nRun: python manage.py runserver')

    def _create_departments(self):
        from services.models import Department
        
        departments_data = [
            {
                'name': 'Education Department',
                'code': 'EDU',
                'description': 'Manages educational institutions, scholarships, and academic programs.',
                'icon': 'bi-mortarboard',
                'color': '#234B70',
                'api_endpoint': '/api/dept/education/',
            },
            {
                'name': 'Revenue Department',
                'code': 'REV',
                'description': 'Handles income certificates, caste certificates, and property records.',
                'icon': 'bi-bank',
                'color': '#517C73',
                'api_endpoint': '/api/dept/revenue/',
            },
            {
                'name': 'Health Department',
                'code': 'HEALTH',
                'description': 'Manages public health schemes, medical records, and hospital registrations.',
                'icon': 'bi-heart-pulse',
                'color': '#C55353',
                'api_endpoint': '/api/dept/health/',
            },
            {
                'name': 'Employment Department',
                'code': 'EMP',
                'description': 'Facilitates employment registration, job placements, and skill development.',
                'icon': 'bi-briefcase',
                'color': '#C58B37',
                'api_endpoint': '/api/dept/employment/',
            },
            {
                'name': 'Social Welfare Department',
                'code': 'SW',
                'description': 'Administers pension schemes, disability benefits, and social welfare programs.',
                'icon': 'bi-people',
                'color': '#517C73',
                'api_endpoint': '/api/dept/social-welfare/',
            },
        ]
        
        for data in departments_data:
            dept, created = Department.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Created department: {dept.name}')
            else:
                self.stdout.write(f'  → Department already exists: {dept.name}')

    def _create_services(self):
        from services.models import Department, GovernmentService
        
        services_data = [
            {
                'dept_code': 'EDU',
                'name': 'Scholarship Application',
                'slug': 'scholarship-application',
                'description': 'Apply for educational scholarships based on merit and financial need.',
                'eligibility': 'Students enrolled in recognized institutions with annual family income below 6 Lakhs.',
                'required_documents': 'Income Certificate, Bonafide Certificate, Marksheets, Bank Passbook',
                'icon': 'bi-award',
                'processing_time': '15-30 working days',
            },
            {
                'dept_code': 'REV',
                'name': 'Income Certificate',
                'slug': 'income-certificate',
                'description': 'Obtain an official income certificate for various government purposes.',
                'eligibility': 'All citizens with valid address proof.',
                'required_documents': 'Address Proof, Identity Proof, Income Declaration',
                'icon': 'bi-file-earmark-text',
                'processing_time': '7-10 working days',
            },
            {
                'dept_code': 'REV',
                'name': 'Caste Certificate',
                'slug': 'caste-certificate',
                'description': 'Apply for a caste certificate for reservations and welfare schemes.',
                'eligibility': 'Citizens belonging to SC/ST/OBC categories with valid documents.',
                'required_documents': 'Caste Proof, Identity Proof, Address Proof',
                'icon': 'bi-card-text',
                'processing_time': '10-15 working days',
            },
            {
                'dept_code': 'HEALTH',
                'name': 'Health Scheme Registration',
                'slug': 'health-scheme-registration',
                'description': 'Register for state government health insurance and wellness programs.',
                'eligibility': 'All residents with annual family income below 5 Lakhs.',
                'required_documents': 'Identity Proof, Address Proof, Income Certificate',
                'icon': 'bi-heart-pulse',
                'processing_time': '5-7 working days',
            },
            {
                'dept_code': 'EMP',
                'name': 'Employment Registration',
                'slug': 'employment-registration',
                'description': 'Register at the employment exchange for job placement assistance.',
                'eligibility': 'Unemployed citizens with minimum educational qualifications.',
                'required_documents': 'Educational Certificates, Identity Proof, Address Proof',
                'icon': 'bi-briefcase',
                'processing_time': '3-5 working days',
            },
            {
                'dept_code': 'SW',
                'name': 'Pension Application',
                'slug': 'pension-application',
                'description': 'Apply for old age, widow, or disability pension under government welfare schemes.',
                'eligibility': 'Citizens above 60 years, widows, or persons with disabilities.',
                'required_documents': 'Age Proof, Identity Proof, Income Certificate, Category Certificate',
                'icon': 'bi-people',
                'processing_time': '20-30 working days',
            },
        ]
        
        for data in services_data:
            dept_code = data.pop('dept_code')
            try:
                dept = Department.objects.get(code=dept_code)
                service, created = GovernmentService.objects.get_or_create(
                    slug=data['slug'],
                    defaults={'department': dept, **data}
                )
                if created:
                    self.stdout.write(f'  ✓ Created service: {service.name}')
                else:
                    self.stdout.write(f'  → Service already exists: {service.name}')
            except Department.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Department {dept_code} not found!'))

    def _create_users(self):
        from accounts.models import CitizenProfile
        from services.models import Department
        
        users_data = [
            {
                'username': 'citizen1',
                'password': 'Demo@12345',
                'first_name': 'Ravi',
                'last_name': 'Kumar',
                'email': 'ravi.kumar@demo.esaManvay.in',
                'role': 'citizen',
                'phone': '9876543210',
                'address': '12, MG Road, Bengaluru, Karnataka 560001',
            },
            {
                'username': 'citizen2',
                'password': 'Demo@12345',
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'email': 'priya.sharma@demo.esaManvay.in',
                'role': 'citizen',
                'phone': '9876543211',
                'address': '45, Nehru Nagar, Mumbai, Maharashtra 400001',
            },
            {
                'username': 'citizen3',
                'password': 'Demo@12345',
                'first_name': 'Suresh',
                'last_name': 'Patel',
                'email': 'suresh.patel@demo.esaManvay.in',
                'role': 'citizen',
                'phone': '9876543212',
                'address': '8, Ashok Vihar, Delhi 110052',
            },
            {
                'username': 'official1',
                'password': 'Demo@12345',
                'first_name': 'Meena',
                'last_name': 'Singh',
                'email': 'meena.singh@gov.esaManvay.in',
                'role': 'official',
                'phone': '9800001001',
                'address': 'Education Department Office, Secretariat, Bengaluru',
                'dept_code': 'EDU',
            },
            {
                'username': 'admin_demo',
                'password': 'Demo@12345',
                'first_name': 'Admin',
                'last_name': 'User',
                'email': 'admin@esaManvay.in',
                'role': 'admin',
                'phone': '9800000000',
                'address': 'e-Samanvay Portal Administration, Secretariat',
            },
        ]
        
        for data in users_data:
            if User.objects.filter(username=data['username']).exists():
                self.stdout.write(f'  → User already exists: {data["username"]}')
                continue
            
            user = User.objects.create_user(
                username=data['username'],
                password=data['password'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=data['email'],
            )
            if data['role'] in ('admin',):
                user.is_staff = True
                user.save()
            
            profile = user.citizen_profile
            profile.phone = data['phone']
            profile.address = data['address']
            profile.role = data['role']
            profile.is_verified = True
            
            if data.get('dept_code'):
                try:
                    profile.department = Department.objects.get(code=data['dept_code'])
                except Department.DoesNotExist:
                    pass
            
            profile.save()
            self.stdout.write(f'  ✓ Created user: {data["username"]} ({data["role"]})')

    def _create_applications(self):
        from services.models import GovernmentService
        from applications.models import Application, ApplicationStatusHistory
        from accounts.models import CitizenProfile, Notification
        
        citizen_usernames = ['citizen1', 'citizen2', 'citizen3']
        
        applications_data = [
            {
                'username': 'citizen1',
                'service_slug': 'scholarship-application',
                'status': 'approved',
                'form_data': {'applicant_name': 'Ravi Kumar', 'institution': 'BMS College of Engineering', 'course': 'B.Tech Computer Science', 'annual_income': '240000', 'academic_percentage': '82.5'},
                'remarks': 'Application approved. Scholarship amount of ₹25,000 will be disbursed in 3 working days.',
                'history': [
                    ('', 'submitted', 'Application submitted by citizen.'),
                    ('submitted', 'verification_pending', 'Automated identity and income verification triggered.'),
                    ('verification_pending', 'under_review', 'Documents verified. Sent for department review.'),
                    ('under_review', 'approved', 'Application approved. Scholarship amount of ₹25,000 will be disbursed.'),
                ],
            },
            {
                'username': 'citizen1',
                'service_slug': 'income-certificate',
                'status': 'under_review',
                'form_data': {'applicant_name': 'Ravi Kumar', 'address': '12, MG Road, Bengaluru', 'annual_income': '240000', 'occupation': 'Software Developer'},
                'remarks': 'Under review by Revenue Department official.',
                'history': [
                    ('', 'submitted', 'Application submitted by citizen.'),
                    ('submitted', 'verification_pending', 'Identity verification completed.'),
                    ('verification_pending', 'under_review', 'Documents received. Verification in progress.'),
                ],
            },
            {
                'username': 'citizen2',
                'service_slug': 'health-scheme-registration',
                'status': 'submitted',
                'form_data': {'applicant_name': 'Priya Sharma', 'date_of_birth': '1990-05-15', 'address': '45, Nehru Nagar, Mumbai'},
                'remarks': '',
                'history': [
                    ('', 'submitted', 'Application submitted by citizen.'),
                ],
            },
            {
                'username': 'citizen2',
                'service_slug': 'caste-certificate',
                'status': 'rejected',
                'form_data': {'applicant_name': 'Priya Sharma', 'address': '45, Nehru Nagar, Mumbai', 'caste_category': 'OBC', 'annual_income': '480000'},
                'remarks': 'Supporting documents are incomplete. Please reapply with valid caste proof from your village/ward.',
                'history': [
                    ('', 'submitted', 'Application submitted by citizen.'),
                    ('submitted', 'under_review', 'Documents received for review.'),
                    ('under_review', 'rejected', 'Supporting documents are incomplete. Please reapply with valid caste proof.'),
                ],
            },
            {
                'username': 'citizen3',
                'service_slug': 'employment-registration',
                'status': 'approved',
                'form_data': {'applicant_name': 'Suresh Patel', 'qualification': 'B.Sc. Computer Science', 'skills': 'Python, Java, SQL', 'employment_type': 'Full-time'},
                'remarks': 'Registration successful. Your employment card will be issued within 5 working days.',
                'history': [
                    ('', 'submitted', 'Application submitted by citizen.'),
                    ('submitted', 'under_review', 'Application forwarded to Employment Exchange.'),
                    ('under_review', 'approved', 'Registration successful. Employment card issued.'),
                ],
            },
            {
                'username': 'citizen3',
                'service_slug': 'pension-application',
                'status': 'verification_pending',
                'form_data': {'applicant_name': 'Suresh Patel', 'date_of_birth': '1960-01-20', 'address': '8, Ashok Vihar, Delhi', 'pension_category': 'old_age'},
                'remarks': '',
                'history': [
                    ('', 'submitted', 'Application submitted by citizen.'),
                    ('submitted', 'verification_pending', 'Identity and age verification in progress.'),
                ],
            },
        ]
        
        official = User.objects.filter(username='official1').first()
        
        for data in applications_data:
            user = User.objects.filter(username=data['username']).first()
            if not user:
                continue
            
            try:
                service = GovernmentService.objects.get(slug=data['service_slug'])
            except GovernmentService.DoesNotExist:
                continue
            
            # Check if already exists
            if Application.objects.filter(citizen=user, service=service).exists():
                self.stdout.write(f'  → Application already exists for {data["username"]} - {service.name}')
                continue
            
            app = Application.objects.create(
                citizen=user,
                service=service,
                form_data=data['form_data'],
                status=data['status'],
                department_remarks=data['remarks'],
                processed_by=official if data['status'] in ('approved', 'rejected') else None,
            )
            
            # Create history with varied timestamps
            base_time = timezone.now() - datetime.timedelta(days=random.randint(2, 30))
            for i, (prev, new, remarks) in enumerate(data['history']):
                ApplicationStatusHistory.objects.create(
                    application=app,
                    previous_status=prev,
                    new_status=new,
                    remarks=remarks,
                    updated_by=official if prev else user,
                    timestamp=base_time + datetime.timedelta(hours=i * 24 + random.randint(1, 12)),
                )
            
            # Notifications
            Notification.objects.create(
                user=user,
                title=f'Application {app.status.title()}: {service.name}',
                message=f'Your application {app.reference_number} is {app.status}.',
                notification_type='success' if app.status == 'approved' else ('error' if app.status == 'rejected' else 'info'),
                related_application_id=app.id,
                is_read=random.choice([True, False]),
            )
            
            self.stdout.write(f'  ✓ Created application: {app.reference_number} ({service.name}) for {data["username"]}')

    def _create_integration_logs(self):
        from integrations.models import IntegrationLog
        from services.models import Department
        from accounts.models import CitizenProfile
        
        citizens = CitizenProfile.objects.filter(role='citizen')[:3]
        departments = list(Department.objects.filter(is_active=True))
        
        if not departments:
            return
        
        endpoints = [
            '/api/verify-identity/{cid}/',
            '/api/verify-income/{cid}/',
            '/api/dept/education/',
            '/api/dept/revenue/',
            '/api/dept/health/',
            '/api/applications/',
        ]
        
        systems = [
            'Shared Citizen Registry',
            'Revenue Department API',
            'Education Department API',
            'Health Department API',
            'Employment Department API',
        ]
        
        import datetime as dt
        
        for i in range(25):
            dept = random.choice(departments)
            citizen = random.choice(list(citizens)) if citizens else None
            citizen_id = citizen.citizen_id if citizen else ''
            
            endpoint = random.choice(endpoints).format(cid=citizen_id)
            success = random.random() > 0.15
            req_time = timezone.now() - dt.timedelta(hours=random.randint(0, 72))
            resp_time = req_time + dt.timedelta(milliseconds=random.randint(50, 800))
            
            if IntegrationLog.objects.count() >= 50:
                break
            
            IntegrationLog.objects.create(
                department=dept,
                target_system=random.choice(systems),
                api_endpoint=endpoint,
                method='GET',
                request_timestamp=req_time,
                response_timestamp=resp_time,
                http_status_code=200 if success else random.choice([500, 503]),
                is_success=success,
                response_summary=f'{"SUCCESS" if success else "FAILED"} | {dept.name} API response | Records processed: {random.randint(1, 100)}' if success else '',
                error_details='' if success else 'Connection timeout / Service unavailable',
                citizen_id=citizen_id,
                request_context='Automated integration / Demo seed data',
            )
        
        self.stdout.write(f'  ✓ Created integration logs')
