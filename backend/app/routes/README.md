# FlatSplit – Electricity Bill Splitter

FlatSplit is a web-based electricity bill management application designed to simplify electricity bill sharing among flatmates. It allows a flat admin to upload electricity bills, extract bill information, calculate individual member shares based on the number of days stayed, and track payment statuses.

## Features

### Admin Features
- Secure admin login and authentication.
- Register and manage flat members.
- Upload electricity bills in PDF format.
- Automatically extract electricity bill details.
- Review and confirm uploaded bills.
- Calculate and split bills among members.
- View all member payment records.
- Monitor member activities through activity logs.
- Manage bill reminders.

### Member Features
- Secure member login.
- View assigned electricity bills.
- View individual bill shares.
- Check payment status.
- Mark payments as paid or unpaid for tracking.

### Background Tasks and Notifications
- Automated bill reminder processing.
- Email notifications.
- SMS notification queue management.
- Scheduled background tasks using Celery Beat.

## Technology Stack

**Frontend**
- Next.js
- React
- TypeScript
- Tailwind CSS

**Backend**
- Python
- FastAPI
- REST API

**Database**
- MongoDB

**Background Processing**
- Celery
- Redis

**Email Testing**
- Mailpit

**Other Tools**
- Git
- GitHub
- Swagger / OpenAPI

## Project Structure

```text
flat-electricity-bill-splitter/
│
├── backend/
│   └── app/
│       ├── routes/
│       ├── auth.py
│       ├── database.py
│       ├── models.py
│       ├── calculations.py
│       ├── pdf_extractor.py
│       ├── activity_service.py
│       ├── tasks.py
│       └── celery_app.py
│
├── frontend/
│   └── src/
│       └── app/
│
├── .venv/
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd flat-electricity-bill-splitter
```

### 2. Set Up Python Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

Install backend dependencies using the project's requirements file.

```bash
pip install -r backend/requirements.txt
```

### 3. Start the Backend

```powershell
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL: http://127.0.0.1:8000

API Documentation: http://127.0.0.1:8000/docs

### 4. Start the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL: http://localhost:3000

### 5. Start Supporting Services

Start the configured MongoDB, Redis, and Mailpit services using the project's Docker configuration.

## Application Workflow

1. Admin logs into the application.
2. Admin registers flat members.
3. Admin uploads the electricity bill PDF.
4. The system extracts the bill details.
5. Admin reviews and confirms the bill.
6. The system calculates individual member shares based on days stayed.
7. Members log in and view their assigned bills.
8. Members update their payment status.
9. Admin monitors payment records and activity logs.
10. Background tasks process bill reminders.

## API Documentation

FastAPI automatically provides interactive API documentation through Swagger UI.

http://127.0.0.1:8000/docs

## Security Notes

- Passwords are stored as hashes.
- Protected API routes use token-based authentication.
- Admin and member permissions are checked.
- Environment variables should be used for sensitive configuration.
- Never commit passwords, secret keys, access tokens, or database credentials.

## Future Enhancements

- Integration with a real SMS gateway.
- Online payment gateway integration.
- Advanced payment reports.
- Cloud deployment.
- Improved PDF extraction for different electricity bill formats.

## Project Status

Core application features have been implemented and tested locally.

**Note:** Payment status updates are currently for tracking purposes and do not transfer money.

## Author

Developed as a full-stack software engineering project.