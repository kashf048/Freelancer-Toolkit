# Freelancer Toolkit Backend

A Flask-based backend with MongoDB for the Freelancer Toolkit application.

## Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ./venv/Scripts/activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables (copy `.env.example` to `.env`):
   ```bash
   cp .env.example .env
   ```

4. Start MongoDB (make sure it's running on localhost:27017)

5. Run the application:
   ```bash
   python run.py
   ```

## API Endpoints

### Authentication
- POST /api/auth/login - User login
- POST /api/auth/signup - User registration
- POST /api/auth/forgot-password - Request password reset
- POST /api/auth/reset-password - Reset password
- GET /api/auth/me - Get current user

### Clients
- GET /api/clients - Get all clients
- GET /api/clients/:id - Get client by ID
- POST /api/clients - Create client
- PUT /api/clients/:id - Update client
- DELETE /api/clients/:id - Delete client
- GET /api/clients/stats - Get client statistics

### Projects
- GET /api/projects - Get all projects
- GET /api/projects/:id - Get project by ID
- POST /api/projects - Create project
- PUT /api/projects/:id - Update project
- DELETE /api/projects/:id - Delete project
- GET /api/projects/stats - Get project statistics

### Invoices
- GET /api/invoices - Get all invoices
- GET /api/invoices/:id - Get invoice by ID
- POST /api/invoices - Create invoice
- PUT /api/invoices/:id - Update invoice
- DELETE /api/invoices/:id - Delete invoice
- POST /api/invoices/:id/mark-paid - Mark invoice as paid
- GET /api/invoices/stats - Get invoice statistics

### Documents
- GET /api/documents - Get all documents
- GET /api/documents/:id - Get document by ID
- POST /api/documents - Create document
- PUT /api/documents/:id - Update document
- DELETE /api/documents/:id - Delete document
- POST /api/documents/:id/generate-pdf - Generate PDF

### Calendar/Events
- GET /api/events - Get all events
- GET /api/events/:id - Get event by ID
- POST /api/events - Create event
- PUT /api/events/:id - Update event
- DELETE /api/events/:id - Delete event

### Payments
- GET /api/payments - Get all payments
- POST /api/payments/create-intent - Create payment intent
- POST /api/payments/webhook - Stripe webhook
- GET /api/payments/analytics - Get payment analytics

### Settings
- GET /api/settings - Get user settings
- PUT /api/settings/profile - Update profile
- PUT /api/settings/business - Update business settings
- PUT /api/settings/notifications - Update notification preferences
- PUT /api/settings/security - Update security settings
- POST /api/settings/change-password - Change password

### Admin
- GET /api/admin/dashboard - Get dashboard stats
- GET /api/admin/users - Get all users
- PUT /api/admin/users/:id/role - Update user role
- PUT /api/admin/users/:id/toggle-status - Toggle user status
- PUT /api/admin/users/:id/toggle-admin - Toggle admin status
- DELETE /api/admin/users/:id - Delete user
- GET /api/admin/tools - Get all tools
- POST /api/admin/tools - Create tool
- PUT /api/admin/tools/:id - Update tool
- DELETE /api/admin/tools/:id - Delete tool
- PUT /api/admin/tools/:id/toggle-status - Toggle tool status
- GET /api/admin/analytics - Get analytics
- GET /api/admin/settings - Get system settings
- PUT /api/admin/settings - Update system settings

### Dashboard
- GET /api/dashboard - Get main dashboard with stats and charts
- GET /api/dashboard/summary - Get quick summary stats
- GET /api/dashboard/activity - Get recent activity feed

### Time Tracking
- GET /api/time-tracking - Get all time entries
- GET /api/time-tracking/:id - Get time entry by ID
- POST /api/time-tracking - Create time entry
- PUT /api/time-tracking/:id - Update time entry
- DELETE /api/time-tracking/:id - Delete time entry
- GET /api/time-tracking/project/:id - Get time entries for project
- GET /api/time-tracking/project/:id/summary - Get time summary for project
- GET /api/time-tracking/analytics - Get time tracking analytics
- POST /api/time-tracking/timer/start - Start a timer
- POST /api/time-tracking/timer/:id/stop - Stop a timer
- GET /api/time-tracking/running - Get running timers

### Notifications
- GET /api/notifications - Get all notifications
- GET /api/notifications/unread-count - Get unread count
- PUT /api/notifications/:id/read - Mark notification as read
- PUT /api/notifications/read-all - Mark all as read
- DELETE /api/notifications/:id - Delete notification
- DELETE /api/notifications/clear-read - Clear all read notifications

### Reports
- GET /api/reports/revenue - Get revenue report
- GET /api/reports/clients - Get clients report
- GET /api/reports/projects - Get projects report
- GET /api/reports/invoices - Get invoices report
- POST /api/reports/export - Export report data

### File Uploads
- POST /api/uploads/image - Upload image
- POST /api/uploads/document - Upload document
- POST /api/uploads/avatar - Upload avatar
- GET /api/uploads/images/:filename - Get image
- GET /api/uploads/documents/:filename - Get document
- GET /api/uploads/avatars/:filename - Get avatar
- DELETE /api/uploads/:type/:filename - Delete file
- GET /api/uploads/:type/:filename/info - Get file info

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── client.py
│   │   ├── project.py
│   │   ├── invoice.py
│   │   ├── document.py
│   │   ├── event.py
│   │   ├── payment.py
│   │   ├── tool.py
│   │   ├── time_entry.py
│   │   └── notification.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── clients.py
│   │   ├── projects.py
│   │   ├── invoices.py
│   │   ├── documents.py
│   │   ├── events.py
│   │   ├── payments.py
│   │   ├── settings.py
│   │   ├── admin.py
│   │   ├── dashboard.py
│   │   ├── time_tracking.py
│   │   ├── notifications.py
│   │   ├── reports.py
│   │   └── uploads.py
│   └── utils/
│       ├── __init__.py
│       ├── auth.py
│       ├── helpers.py
│       ├── file_upload.py
│       └── email.py
├── uploads/           # Created at runtime
│   ├── images/
│   ├── documents/
│   └── avatars/
├── requirements.txt
├── run.py
├── seed.py
└── .env.example
```

