\# FlatSplit – Electricity Bill Splitter



FlatSplit is a web-based electricity bill management system designed for flats and shared accommodations. It helps flat administrators upload electricity bills, extract bill details, calculate individual shares, and track member payments.



\## Features



\### Admin

\- Secure login and role-based access.

\- Register and manage flat members.

\- Upload electricity bill PDFs.

\- Extract bill details from uploaded PDFs.

\- Review and confirm extracted bill information.

\- Calculate electricity bill shares based on days stayed.

\- Track payment status.

\- View activity logs.

\- Manage payment reminders.



\### Members

\- Secure member login.

\- View assigned electricity bills.

\- View individual bill shares.

\- Check payment status.

\- Mark payments as paid.



\### Background Tasks

\- Celery task processing.

\- Redis message broker.

\- Email payment reminders.

\- SMS notification queue.

\- Scheduled reminder processing.



\## Technology Stack



| Component | Technology |

|---|---|

| Frontend | Next.js, React, TypeScript, Tailwind CSS |

| Backend | Python, FastAPI |

| Database | MongoDB |

| Background Tasks | Celery |

| Message Broker | Redis |

| API Testing | Swagger UI |

| Email Testing | Mailpit |

| Version Control | Git and GitHub |



\## Project Structure



```text

flat-electricity-bill-splitter/

├── backend/

│   ├── app/

│   │   ├── routes/

│   │   ├── auth.py

│   │   ├── database.py

│   │   ├── models.py

│   │   ├── calculations.py

│   │   ├── pdf\_extractor.py

│   │   ├── activity\_service.py

│   │   ├── tasks.py

│   │   └── celery\_app.py

│   ├── main.py

│   └── requirements.txt

├── frontend/

│   └── src/

├── docker-compose.yml

├── .gitignore

└── README.md

```



\## Setup Instructions



\### 1. Clone the Repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd flat-electricity-bill-splitter

```



\### 2. Create and Activate Python Environment



```powershell

python -m venv .venv

.venv\\Scripts\\activate

```



\### 3. Install Backend Dependencies



```powershell

pip install -r backend/requirements.txt

```



\### 4. Configure Environment Variables



Create the required environment configuration using the variables expected by the backend and frontend.



Do not upload passwords, API keys, database credentials, or secret tokens to GitHub.



\### 5. Start Supporting Services



Start MongoDB, Redis, and Mailpit using the provided Docker Compose configuration.



```powershell

docker compose up -d

```



\### 6. Start the Backend



```powershell

cd backend

uvicorn main:app --reload --host 127.0.0.1 --port 8000

```



Backend API documentation:



http://127.0.0.1:8000/docs



\### 7. Start the Frontend



Open another terminal:



```powershell

cd frontend

npm install

npm run dev

```



Frontend:



http://localhost:3000



\## Application Workflow



1\. Admin logs in.

2\. Admin registers flat members.

3\. Admin uploads an electricity bill PDF.

4\. The system extracts the bill details.

5\. Admin reviews and confirms the details.

6\. The system calculates individual shares.

7\. Members log in and view their assigned shares.

8\. Members update their payment status.

9\. Admin monitors payments and activity logs.



\## Security



\- Password hashing.

\- Token-based authentication.

\- Role-based access control.

\- Environment-based configuration.

\- Sensitive files excluded from version control.



\## Current Project Status



Core features have been implemented and tested locally, including authentication, PDF bill extraction, bill splitting, payment tracking, activity logs, and email reminder processing.



SMS notifications are currently queued for processing; a real SMS gateway integration is not yet configured.



\*\*Note:\*\* Payment tracking records payment status. It does not transfer money.



\## Future Enhancements



\- Real SMS gateway integration.

\- Online payment gateway.

\- Advanced reports and analytics.

\- Cloud deployment.

\- Improved PDF extraction.



\## Author



Developed as a full-stack software project.

## Assessment Calculation Rules

### Electricity Tariff

- First 100 units: ₹2 per unit.
- Next 100 units: ₹3.50 per unit.
- Above 200 units: ₹5.50 per unit.
- Fixed charge: ₹60.

Example: For 260 units, the calculated bill is ₹940.

### Bill Splitting and Rounding

The bill is divided proportionally according to the number of days each member stayed.

The application uses the Largest Remainder Method:
- Calculate each member's exact proportional share.
- Initially assign the whole-rupee portion.
- Distribute remaining rupees to members with the largest fractional remainders.
- If remainders are equal, the earlier member in the input list receives priority.

This ensures that all member shares add up exactly to the total bill amount.

## Automated Tests

Run the calculation tests from the project root:

`python -m pytest backend/tests/test_calculations.py -v`

Latest verified result: 9 tests passed.

## Local Services

Run MongoDB, Redis, and Mailpit:

`docker compose up -d`

Mailpit email inbox: http://localhost:8025

## LLM Configuration

The application supports `FAKE_LLM=true` for a predictable local response without requiring a paid LLM service. The LLM is intended to explain bill information, not perform electricity tariff or bill-splitting calculations. All calculations are performed by Python functions.

## Known Limitations

- SMS messages are queued in the MongoDB `sms_outbox` collection; no real SMS gateway is configured.
- Payment tracking records payment status but does not process actual payments.
- Cloud deployment and online payment integration are not included.

