
import logging

from fastapi import FastAPI, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from pybreaker import CircuitBreaker, CircuitBreakerError
from contextlib import asynccontextmanager

from database import engine, SessionLocal, Base
from models import Contact
from schemas import ContactRequest
import models  # Important: Contact model register karne ke liye


logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Application Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # Application Shutdown
    await engine.dispose()

app = FastAPI(title="Company Contact API",lifespan=lifespan)


# Circuit Breaker Configuration
contact_breaker = CircuitBreaker(
    fail_max=3,
    reset_timeout=30
)


# Database operation
def save_contact(data: ContactRequest):

    db = SessionLocal()

    try:

        contact = Contact(
            full_name=data.fullName,
            gender=data.gender,
            date_of_birth=data.dateOfBirth,
            profession=data.profession,
            college_name=data.collegeName,
            profession_description=data.professionDescription,
            contact_number=data.contactNumber,
            contact_address=data.contactAddress
        )

        db.add(contact)
        db.commit()
        db.refresh(contact)

        return contact.id

    except SQLAlchemyError:
        db.rollback()
        raise

    finally:
        db.close()


@app.get("/")
def home():

    return {
        "message": "Company Contact API is running"
    }


@app.post("/api/contact")
async def create_contact(data: ContactRequest):

    try:

        async with SessionLocal() as db:

            new_contact = Contact(
                college_name=data.collegeName,
                # Add other fields as needed
                gender=data.gender,
                date_of_birth=data.dateOfBirth,
                profession=data.profession,
                profession_description=data.professionDescription,
                contact_number=data.contactNumber,
                contact_address=data.contactAddress,
                full_name=data.fullName
            )

            db.add(new_contact)
            await db.commit()
            await db.refresh(new_contact)

            return {
                "success": True,
                "message": "Contact saved successfully",
                "contact_id": new_contact.id
            }

    except CircuitBreakerError:

        raise HTTPException(
            status_code=503,
            detail="Database temporarily unavailable. Please try later."
        )

    except SQLAlchemyError as e:
        await db.rollback()

        logger.exception("Database error occurred")

        raise HTTPException(
            status_code=500,
            detail=str(e.orig)
        )


@app.get("/api/circuit-status")
def circuit_status():

    return {
        "state": contact_breaker.current_state,
        "failures": contact_breaker.fail_counter
    }
