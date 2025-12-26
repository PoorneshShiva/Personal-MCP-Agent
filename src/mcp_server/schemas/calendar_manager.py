"""
Pydantic models for Google Calendar management.

This module defines the data structures for creating and deleting
Google Calendars using Pydantic for data validation.
"""
from pydantic import BaseModel, Field
from typing import Optional

class CreateCalendarInput(BaseModel):
    """
    Input model for creating a new Google Calendar.
    """
    name: str = Field(
        ...,
        description="Display name of the calendar"
    )
    timezone: str = Field(
        default="Asia/Kolkata",
        description="Time zone of the calendar (IANA format)"
    )
    description: Optional[str] = Field(
        default=None,
        description="Optional description of the calendar"
    )
 
class DeleteCalendarInput(BaseModel):
    """
    Input model for deleting a Google Calendar.
    """
    calendar_id: str = Field(
        ...,
        description="Unique identifier of the calendar to delete"
    )