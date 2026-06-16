from pydantic import BaseModel
from typing import List

class EmailAddressResponse(BaseModel):
    email: str

class InboxItem(BaseModel):
    id: str
    sender: str
    subject: str
    time: str

class EmailDetailResponse(BaseModel):
    id: str
    sender: str
    subject: str
    time: str
    body: str

class ErrorResponse(BaseModel):
    error: str
