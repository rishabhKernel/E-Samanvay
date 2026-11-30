# e-Samanvay – Integrated Government Services & Interoperability Portal

**One Citizen. One Portal. Connected Services.**

> **Academic Disclaimer:** e-Samanvay is an academic full-stack Django project prototype created for educational demonstration purposes only. It is not an official government website and does not connect to Aadhaar, DigiLocker, or any real government databases. All Citizen IDs and departmental APIs are simulated.

---

## Overview

Different government departments often maintain separate digital platforms that do not communicate effectively, leading to repeated data entry, duplicate records, and delays in application processing. **e-Samanvay** demonstrates how a unified citizen portal can connect independent departmental systems using REST APIs, a shared citizen registry, centralized application tracking, and real-time integration monitoring.

---

## Key Features

- **Unified Citizen Portal:** Single sign-on access to services across Education, Revenue, Health, Employment, and Social Welfare departments.
- **Shared Citizen Registry:** Citizen profile details (Citizen ID, name, email, phone, address) are automatically pre-filled in service application forms to eliminate repeated data entry.
- **Dynamic Service Applications:** Service-specific forms with file upload validation (PDF/JPG/PNG up to 5MB) and unique application reference numbers.
- **Application Tracking & Timeline:** Real-time status history (`Submitted → Verification Pending → Under Review → Approved / Rejected`) with official remarks.
- **Interoperability & Integration Dashboard:** Live simulated departmental REST APIs with a **Test Integration** trigger, success/failure logging, response latency tracking, and Chart.js visualizations.
- **Automated Cross-Department Workflow:** Submitting a Scholarship Application automatically triggers simulated Identity Verification and Revenue Department Income Verification API calls.
- **Role-Based Access Control:** Separate workflows and permissions for **Citizens**, **Department Officials** (scoped to their assigned department), and **Administrators**.
- **Light & Dark Theme Toggle:** Light theme by default with persistent `localStorage` dark/light mode across all pages.
- **In-App Notifications:** Database-backed notifications with unread counts and mark-as-read functionality.

---

## Technology Stack

- **Backend:** Python, Django, Django REST Framework (DRF), Django Authentication & ORM
- **Frontend:** HTML5, CSS3 (Custom CSS variables), Bootstrap 5, Vanilla JavaScript, Bootstrap Icons, Chart.js, Inter Font
- **Database:** SQLite (development), structured with Django migrations for easy PostgreSQL migration

---

## Project Structure

```text
e_samanvay/
├── manage.py
├── requirements.txt
├── README.md
├── config/                 # Django project settings & root URLs
├── accounts/               # CitizenProfile, Notification, auth views & seed command
├── services/               # Department, GovernmentService, service directory & apply views
├── applications/           # Application, ApplicationStatusHistory, official dashboard
├── integrations/           # IntegrationLog, IntegrationService, DRF APIs & monitor
├── templates/              # Reusable base templates & app templates
├── static/
│   ├── css/style.css       # Light/dark theme variables & portal design system
│   ├── js/theme.js         # Flash-free theme switcher
│   ├── js/main.js          # Sidebar, notifications, Chart.js & AJAX integration tests
│   └── images/             # Custom e-Samanvay SVG logo & favicon
└── media/                  # Uploaded application documents
```

---

## Installation & Setup

### 1. Create and Activate Virtual Environment

**Windows (PowerShell / CMD):**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Apply Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Seed Sample Demo Data
```bash
python manage.py seed_demo_data
```

### 5. Create Superuser (Optional)
```bash
python manage.py createsuperuser
```

### 6. Start the Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` in your browser.

---

## Demo Account Credentials

*(Development/academic demonstration accounts created by `seed_demo_data`)*

| Role | Username | Password | Access |
|---|---|---|---|
| Citizen | `citizen1` | `Demo@12345` | Citizen Dashboard, Services, My Applications, Profile |
| Citizen | `citizen2` | `Demo@12345` | Citizen Dashboard, Services, My Applications, Profile |
| Department Official (Education) | `official1` | `Demo@12345` | Official Dashboard (Education Dept), Integration Monitor |
| Administrator | `admin_demo` | `Demo@12345` | Full Official Dashboard, Django Admin, Integration Monitor |

---

## API Endpoints

All API endpoints are powered by Django REST Framework and require authentication:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/citizens/` | List simulated citizens (Officials/Admins only) |
| `GET` | `/api/departments/` | List active government departments |
| `GET` | `/api/verify-identity/<citizen_id>/` | Simulated Shared Citizen Registry identity verification |
| `GET` | `/api/verify-income/<citizen_id>/` | Simulated Revenue Department income verification |
| `GET` | `/api/applications/` | List applications (scoped by user role) |
| `GET` | `/api/integration-logs/` | List recent inter-departmental API logs |
| `POST` | `/api/test-integration/<department_id>/` | Trigger a live simulated departmental API health check |
| `GET` | `/api/dept/education/` | Simulated Education Department API |
| `GET` | `/api/dept/revenue/` | Simulated Revenue Department API |
| `GET` | `/api/dept/health/` | Simulated Health Department API |
| `GET` | `/api/dept/employment/` | Simulated Employment Department API |
| `GET` | `/api/dept/social-welfare/` | Simulated Social Welfare Department API |
