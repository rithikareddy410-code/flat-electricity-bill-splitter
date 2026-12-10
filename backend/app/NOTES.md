# Development Notes – FlatSplit

## 1. Naming Conventions

The project follows consistent naming conventions.

### Python Backend
- Python files use `snake_case`, for example `reminder_service.py`.
- Functions and variables use `snake_case`, for example `calculate_electricity_bill`.
- Classes use `PascalCase`.
- Constants use uppercase names, for example `SECRET_KEY`.
- API routes are grouped into separate modules based on functionality.

### Next.js Frontend
- React components use `PascalCase`.
- Variables and functions use `camelCase`.
- TypeScript files use `.tsx` when they contain React components.
- Frontend pages follow the Next.js App Router structure.

## 2. Folder Structure

```text
flat-electricity-bill-splitter/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── tests/
│   │   ├── calculations.py
│   │   ├── database.py
│   │   ├── holiday_service.py
│   │   ├── notification_service.py
│   │   ├── reminder_dispatcher.py
│   │   ├── reminder_service.py
│   │   └── tasks.py
│   │
│   ├── tests/
│   │   └── test_calculations.py
│   └── requirements.txt
│
├── frontend/
│   └── app/
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
└── NOTES.md
```

## 3. AI Assistance

AI assistance was used during development for:
- Understanding FastAPI, MongoDB, Redis, Celery, and Next.js concepts.
- Debugging errors and improving backend and frontend code.
- Reviewing authentication, bill calculations, and reminder workflows.
- Preparing automated tests and documentation.
- Explaining implementation steps and validating expected behavior.

All suggested code was reviewed, executed, and tested locally before being treated as working.

AI-generated suggestions were not accepted blindly. Errors were checked using terminal output, application behavior, and automated tests.

## 4. Example of an Incorrect AI-Generated Suggestion

During backend setup, an initial suggestion was to start the application from the project root using:

`uvicorn backend.main:app --reload`

This did not work because the backend imports expected the `app` package to be resolved from the backend directory.

I identified the problem by checking the Python import error in the terminal.

The working command was:

`cd backend`

`uvicorn main:app --reload --host 127.0.0.1 --port 8000`

This confirmed that AI-generated commands must be tested in the actual project environment before use.

## 5. Testing

Automated calculation tests are maintained in:

`backend/tests/test_calculations.py`

The tests cover:
- Electricity tariff calculations.
- Fixed charges.
- Invalid negative unit values.
- Equal and unequal bill splitting.
- Verification that split amounts add up exactly to the original bill total.

Test command:

`python -m pytest backend/tests/test_calculations.py -v`

Latest verification: **9 tests passed**.