# Development Notes – FlatSplit

## 1. Naming Conventions

### Python Backend
- Files, functions, and variables use snake_case.
- Classes use PascalCase.
- Constants use uppercase names.
- API routes are organized into separate modules.

### Next.js Frontend
- React components use PascalCase.
- Variables and functions use camelCase.
- React pages use TypeScript TSX files.
- Pages follow the Next.js App Router structure.

## 2. Folder Structure

```text
flat-electricity-bill-splitter/
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── calculations.py
│   │   ├── database.py
│   │   ├── holiday_service.py
│   │   ├── notification_service.py
│   │   ├── reminder_dispatcher.py
│   │   ├── reminder_service.py
│   │   └── tasks.py
│   ├── tests/
│   │   └── test_calculations.py
│   └── requirements.txt
├── frontend/
│   └── app/
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
└── NOTES.md
3. AI Assistance
AI assistance was used to understand FastAPI, MongoDB, Redis, Celery, and Next.js; debug backend and frontend errors; review authentication and bill calculation logic; develop automated tests; and prepare project documentation. All AI-generated suggestions were checked by running the application and tests before being accepted.
4. Example of an Incorrect AI-Generated Suggestion
An initial suggestion was to start the backend from the project root using uvicorn backend.main:app --reload. This failed because the backend imports expected the app package to be resolved from the backend directory. I identified the issue from the Python import error. The working command was cd backend followed by uvicorn main:app --reload --host 127.0.0.1 --port 8000. This demonstrated the importance of testing AI-generated commands in the actual project environment.
5. Automated Testing
Test file: backend/tests/test_calculations.py. The tests cover electricity tariff calculations, fixed charges, negative-unit validation, equal and unequal bill splitting, and exact preservation of the total bill amount. Run tests using python -m pytest backend/tests/test_calculations.py -v. Latest result: 9 tests passed.

