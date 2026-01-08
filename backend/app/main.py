from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import auth_router, rooms_router, reservations_router, chat_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Meeting Room Reservation API",
    description="API for managing meeting room reservations",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(rooms_router)
app.include_router(reservations_router)
app.include_router(chat_router)


@app.get("/")
def root():
    return {"message": "Meeting Room Reservation API", "docs": "/docs"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

