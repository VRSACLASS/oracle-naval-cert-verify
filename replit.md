# Certificate Verification System

## Overview
A Flask-based web application for managing and verifying maritime certificates via QR codes. Each certificate gets a unique QR code that links to a verification page displaying certificate details.

## Tech Stack
- **Backend**: Python 3.11, Flask
- **Database**: SQLite (stored in `instance/certificates.db`)
- **QR Generation**: `qrcode` + `Pillow` libraries
- **Frontend**: HTML/CSS (Jinja2 templates)

## Project Structure
```
main.py              - Application entry point (runs on port 5000)
app/
  __init__.py        - Flask app factory
  database.py        - SQLite database setup and helpers
  routes.py          - All route handlers (index, verify, add, delete, QR)
  templates/
    base.html        - Base layout template
    index.html       - Dashboard listing all certificates
    verify.html      - Certificate verification page
    add_certificate.html - Form to add new certificates
  static/
    css/style.css    - Application styles
    qrcodes/         - Directory for QR code storage
```

## Key Features
- Certificate dashboard with all certificates listed
- QR code generation per certificate (encodes verification URL)
- Verification page: displays certificate details or "Not Found" message
- Add/delete certificates
- Sample data seeded on first run (5 certificates)

## Deployment
- Production server: gunicorn on port 5000 (autoscale deployment)
- Custom domain: `verify.vertexmarine.in` (requires CNAME DNS setup)

## QR Code Behavior
- QR codes encode URLs pointing to `https://verify.vertexmarine.in/verify?cert=<certificate_number>`
- When scanned, the QR code opens the verification page on verify.vertexmarine.in

## Certificate Fields
- Certificate Number (unique)
- Vessel Name
- IMO Number
- Issue Date
- Expiry Date
- Status (Valid / Expired / Revoked)
