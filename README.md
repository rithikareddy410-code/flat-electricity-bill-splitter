# FlatSplit – Electricity Bill Splitter

FlatSplit is a web-based electricity bill management system designed for flats and shared accommodations. It helps flat administrators upload electricity bills, extract bill details from PDF files, calculate individual member shares based on days stayed, track payments, and send payment reminders.

## 1. Features

### Admin
- Secure login with email and password.
- Role-based access control.
- Register and manage flat members.
- Upload electricity bill PDF files.
- Extract billing details from uploaded PDFs.
- Review, correct, and confirm extracted bill information.
- Calculate electricity bills using the specified tariff.
- Split bills proportionally based on days stayed.
- Track member payment status.
- View activity logs.
- Send payment reminders.

### Members
- Secure member login.
- View assigned electricity bills.
- View only their individual bill shares.
- Check payment status.
- Mark their own payments as paid.

### Background Processing
- Celery background task processing.
- Redis message broker.
- Email payment reminders.
- SMS outbox storage.
- Background reminder processing.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | MongoDB |
| Background Processing | Celery |
| Message Broker | Redis |
| API Documentation | Swagger UI |
| Email Testing | Mailpit |
| Version Control | Git and GitHub |

## 3. Project Structure

```text
flat-electricity-bill-splitter/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── auth.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── calculations.py
│   │   ├── pdf_extractor.py
│   │   ├── activity_service.py
│   │   ├── tasks.py
│   │   └── celery_app.py
│   │
│   ├── tests/
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   └── src/
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── NOTES.md
└── README.md
```

## 4. Prerequisites

Install the following software before running the application:

- Python 3.10 or later
- Node.js and npm
- Docker Desktop
- Git

## 5. Setup Instructions

### Step 1: Clone the Repository

```bash
git clone https://github.com/rithikareddy410-code/flat-electricity-bill-splitter.git

cd flat-electricity-bill-splitter
```

### Step 2: Start Supporting Services

Make sure Docker Desktop is running.

Execute:

```bash
docker compose up -d
```

This starts the supporting services configured in Docker Compose:

- MongoDB
- Redis
- Mailpit

Check their status:

```bash
docker compose ps
```

### Step 3: Configure Environment Variables

Create a local environment file from the example:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Linux/macOS:**

```bash
cp .env.example .env
```

Update the environment variables if required.

The application supports `FAKE_LLM=true` to run the LLM-related functionality without requiring an external API key.

Do not commit actual API keys, passwords, or secret credentials to GitHub.

### Step 4: Create Python Virtual Environment

From the project root:

```bash
python -m venv .venv
```

Activate the environment.

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

### Step 5: Install Backend Dependencies

```bash
pip install -r backend/requirements.txt
```

### Step 6: Start the Backend

Open a terminal from the project root and execute:

```bash
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### Step 7: Start the Celery Worker

Open another terminal.

Activate the virtual environment and navigate to the backend directory:

```powershell
cd flat-electricity-bill-splitter
.\.venv\Scripts\Activate.ps1
cd backend
```

Start the worker:

```bash
celery -A app.celery_app worker --loglevel=info --pool=solo
```

The worker processes background reminder jobs from the configured queue.

### Step 8: Start the Frontend

Open another terminal:

```bash
cd flat-electricity-bill-splitter/frontend
```

Install frontend dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

http://localhost:3000

## 6. Application URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |
| Mailpit Email Inbox | http://localhost:8025 |

## 7. Application Workflow

1. Admin logs in using email and password.
2. Admin registers flat members.
3. Admin uploads an electricity bill PDF.
4. The system extracts the available bill information.
5. Admin reviews and confirms the extracted details.
6. The system calculates the electricity bill using Python.
7. Admin enters the number of days each member stayed.
8. The system calculates individual shares.
9. Members log in and view their own shares.
10. Members update their payment status.
11. Admin monitors payments and sends reminders.

## 8. Electricity Tariff Calculation

The application follows the specified tariff structure:

| Consumption | Rate |
|---|---:|
| First 100 units | ₹2.00 per unit |
| Next 100 units | ₹3.50 per unit |
| Above 200 units | ₹5.50 per unit |
| Fixed charge | ₹60 |

### Example

For 260 units:

- First 100 units: 100 × ₹2 = ₹200
- Next 100 units: 100 × ₹3.50 = ₹350
- Remaining 60 units: 60 × ₹5.50 = ₹330
- Fixed charge: ₹60

**Total calculated bill = ₹940**

All mathematical calculations are implemented in Python. The LLM is not responsible for performing calculations.

The application compares the calculated amount with the uploaded bill amount and should warn the admin if the difference exceeds ₹5.

## 9. Bill Splitting and Rounding

The bill is divided proportionally according to the number of days each member stayed.

Formula:

```text
Member Share =
Total Bill × (Member Days / Total Days)
```

The application uses the Largest Remainder Method to ensure that the final shares add up exactly to the total bill amount.

The process:

1. Calculate each member's exact proportional share.
2. Assign the whole-rupee portion initially.
3. Calculate the remaining rupees.
4. Distribute the remaining rupees to members with the largest fractional remainders.
5. If fractional remainders are equal, the earlier member in the input list receives priority.

This ensures that no amount is lost during rounding.

## 10. Reminder Rules

The reminder schedule follows the specified assessment rules:

| Days Until Due Date | Reminder |
|---|---|
| More than 7 days | No reminder |
| 7 to 3 days | Email |
| 2 to 0 days | Email + SMS |
| Overdue | Email + SMS and admin summary email |

Reminder rules are stored as data rather than being implemented as separate hardcoded conditional rules.

### Email Notifications

Email notifications are configured for local testing through Mailpit.

### SMS Notifications

SMS messages are stored in the MongoDB `sms_outbox` collection and logged. No paid SMS gateway is required.

### Background Processing

Reminder jobs are submitted to the configured queue and processed by a Celery worker.

## 11. Holiday Checking

Before reminders are queued, the application checks the public-holiday API for India.

- On public holidays, email reminders are sent and SMS is skipped.
- If the holiday API is unavailable, processing continues as a normal day and the failure is logged.

## 12. Bill Status Management

The expected bill status progression is:

```text
UPLOADED
    ↓
CONFIRMED
    ↓
SPLIT
    ↓
SETTLED
```

Invalid status transitions must be rejected.

A bill becomes SETTLED when all members have paid their shares.

## 13. Security

The application includes authentication and access-control mechanisms.

- Password hashing.
- Token-based authentication.
- Role-based access control.
- Member-specific bill share access.
- Environment-based configuration.
- Sensitive files excluded from version control.

Members should only be able to access their own bill shares.

## 14. LLM Configuration

The application supports:

```env
FAKE_LLM=true
```

This configuration allows predictable local testing without an external LLM API key.

The LLM is intended to explain bill information using the application's data retrieval functions:

- `get_bill(bill_id)`
- `get_share(bill_id, member_id)`

The LLM must not perform tariff calculations or bill-splitting calculations. All mathematical operations are handled by Python.

## 15. Automated Tests

Run the calculation tests from the project root with the Python virtual environment activated:

```bash
python -m pytest backend/tests/test_calculations.py -v
```

The previously recorded test result was:

```text
9 passed
```

Run the tests again after setting up the application to verify the current repository version.

## 16. Known Limitations and Implementation Trade-offs

- SMS notifications are stored in the `sms_outbox` collection; a real SMS gateway is not configured.
- Payment tracking records payment status and does not process actual money transfers.
- Cloud deployment and online payment integration are not included.
- External LLM access is not required when using `FAKE_LLM=true`.

Any additional incomplete assessment features should be documented here accurately.

## 17. Stopping the Application

Stop the frontend, backend and Celery worker using `Ctrl + C` in their respective terminals.

Stop the supporting Docker services:

```bash
docker compose down
```

To remove the local Docker volumes and database data as well, use:

```bash
docker compose down -v
```

**Warning:** The second command deletes persisted local database data.

## 18. Repository

GitHub Repository:

https://github.com/rithikareddy410-code/flat-electricity-bill-splitter

## 19. Author

Developed as a full-stack software project using FastAPI, Next.js, MongoDB, Redis and Celery.