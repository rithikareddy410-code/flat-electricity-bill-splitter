

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.auth import router as auth_router
from app.routes.bills import router as bills_router
from app.routes.activity import router as activity_router
from app.scheduler import start_scheduler, stop_scheduler


app = FastAPI(title="Flat Electricity Bill Splitter")


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(auth_router)
app.include_router(bills_router)
app.include_router(activity_router)


@app.on_event("startup")
def startup_event():
    start_scheduler()


@app.on_event("shutdown")
def shutdown_event():
    stop_scheduler()


@app.get("/")
def home():
    return {
        "message": "Welcome to Flat Electricity Bill Splitter!"
    }


@app.get("/health")
def health():
    return {
        "status": "Backend is running"
    }
