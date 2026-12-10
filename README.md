# TrustVault – Secure Document Sharing Platform

## Overview
TrustVault is a Django-based secure document management and sharing application. It allows users to upload private documents, share them with registered users, manage access permissions, and maintain an audit trail of document activities.

## Key Features

- **User Authentication:** Secure user registration and login.
- **Private Document Upload:** Upload PDF, DOC, DOCX, TXT, JPG, JPEG and PNG files (maximum 5 MB).
- **Document Management:** View and manage uploaded documents.
- **Controlled Sharing:** Share documents with specific registered users.
- **Permission Management:** Separate View and Download permissions.
- **Access Revocation:** Document owners can revoke previously granted permissions.
- **Audit Logging:** Records document activities using a SHA-256 hash chain.
- **Private Cloud Storage:** Uses a private Supabase Storage bucket for document storage.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, Django Templates |
| Database | PostgreSQL / SQLite |
| File Storage | Supabase Storage |
| Deployment | Render |
| Security | Django Authentication, CSRF Protection, SHA-256 Audit Hashing |

## Application Workflow

1. Users register and log in.
2. Users upload documents to their private storage.
3. Document owners can share documents with registered users.
4. Owners assign View or Download permissions.
5. Authorized users access documents based on their permissions.
6. Owners can revoke access at any time.
7. Document activities are recorded in the audit log.

## Local Installation

### 1. Clone the repository

```bashgit clone https://github.com/lalitha-vallamkonda/TrustVault.git
cd TrustVault
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Configure the following variables:

```env
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=
SUPABASE_URL=your-supabase-url
SUPABASE_KEY=your-supabase-key
```

Never commit actual credentials or secret keys to GitHub.

### 5. Run database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Live Application

https://trustvault-yo3c.onrender.com

## Project Purpose

TrustVault demonstrates secure document management, controlled file sharing, server-side authorization, private cloud storage, and tamper-evident audit logging.

