# Certificate Verification System

## Overview
A Flask-based web application for managing and verifying maritime certificates via QR codes. Separated into a public verification portal and a password-protected admin panel.

## Tech Stack
- **Backend**: Python 3.11, Flask, Gunicorn
- **Database**: SQLite (stored in `instance/certificates.db`)
- **QR Generation**: `qrcode` + `Pillow` libraries
- **Frontend**: HTML/CSS (Jinja2 templates)
- **Auth**: Session-based admin authentication using ADMIN_PASSWORD env secret

## Project Structure
```
main.py              - Application entry point (runs on port 5000)
app/
  __init__.py        - Flask app factory
  database.py        - SQLite database setup, migrations, and helpers
  routes.py          - Route handlers with login_required decorator
  templates/
    base.html        - Public layout (only shows Verify Certificate link)
    admin_base.html  - Admin layout (Dashboard, Add Certificate, Logout)
    admin_login.html - Admin login page
    verify.html      - Public certificate verification page
    dashboard.html   - Admin certificate list with edit/delete/QR
    add_certificate.html - Admin form to add certificates
    edit_certificate.html - Admin form to edit certificates
  static/
    css/style.css    - Application styles
```

## Routes
### Public (no auth required)
- `GET /` - Redirects to /verify
- `GET /verify` - Certificate verification page
- `GET /verify?cert=<number>` - Verify specific certificate
- `GET /qrcode/<cert_number>` - Generate QR code image

### Admin (login required)
- `GET/POST /admin` - Admin login page
- `GET /admin/logout` - Logout
- `GET /dashboard` - Certificate management dashboard
- `GET/POST /add_certificate` - Add new certificate
- `GET/POST /edit_certificate/<id>` - Edit certificate
- `POST /delete_certificate/<id>` - Delete certificate

## Deployment
- Production server: gunicorn on port 5000 (autoscale deployment)
- Custom domain: `verify.vertexmarine.in` (requires CNAME DNS setup)

## Environment Secrets
- `ADMIN_PASSWORD` - Password for admin login
- `SESSION_SECRET` - Flask session secret key

## QR Code Behavior
- QR codes encode URLs pointing to `https://verify.vertexmarine.in/verify?cert=<certificate_number>`

## Certificate Fields
- Certificate Number (unique)
- Vessel Name
- IMO Number
- Serial No (optional, for EIAPP certificates)
- Issue Date
- Expiry Date
- Status (Valid / Expired / Revoked)
