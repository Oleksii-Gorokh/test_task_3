import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from app.config import settings
from app.scraper import TempMailScraper
from app.schemas import EmailAddressResponse, InboxItem, EmailDetailResponse, ErrorResponse
from typing import List

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

scraper = TempMailScraper()

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await scraper.start()
    except Exception as e:
        logger.error(f"Failed to start scraper at startup: {e}")
    yield
    await scraper.stop()

app = FastAPI(
    title="Temp Mail Scraper API",
    lifespan=lifespan
)

@app.get("/", response_class=JSONResponse)
async def index():
    return {
        "service": "Temp Mail Scraper API",
        "endpoints": {
            "GET /api/email": "Returns the current temp email address",
            "GET /api/inbox": "Returns a list of received emails",
            "GET /api/email/{id}": "Returns full content of a specific email",
            "POST /api/email/refresh": "Generates a new temp email address"
        }
    }

@app.get(
    "/api/email",
    response_model=EmailAddressResponse,
    responses={500: {"model": ErrorResponse}}
)
async def get_email():
    try:
        email = await scraper.get_email()
        return EmailAddressResponse(email=email)
    except Exception as e:
        logger.error(f"Error getting email: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve email address"
        )

@app.get(
    "/api/inbox",
    response_model=List[InboxItem],
    responses={500: {"model": ErrorResponse}}
)
async def get_inbox():
    try:
        inbox = await scraper.get_inbox()
        return [InboxItem(**item) for item in inbox]
    except Exception as e:
        logger.error(f"Error getting inbox: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve inbox messages"
        )

@app.get(
    "/api/email/{email_id}",
    response_model=EmailDetailResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def get_email_by_id(email_id: str):
    try:
        email_data = await scraper.get_email_by_id(email_id)
        if not email_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Email not found"
            )
        return EmailDetailResponse(**email_data)
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error getting email by ID {email_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve email content"
        )

@app.post(
    "/api/email/refresh",
    response_model=EmailAddressResponse,
    responses={500: {"model": ErrorResponse}}
)
async def refresh_email():
    try:
        email = await scraper.refresh_email()
        return EmailAddressResponse(email=email)
    except Exception as e:
        logger.error(f"Error refreshing email: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refresh email address"
        )
