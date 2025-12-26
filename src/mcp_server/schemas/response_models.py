"""
Pydantic models for API responses in the MCP server.

This module defines the data structures for consistent and validated API responses
for calendar and event management endpoints.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Calendar(BaseModel):
    """
    Represents a single Google Calendar.
    """
    id: str = Field(..., description="Unique identifier of the calendar.")
    summary: Optional[str] = Field(None, description="Summary or name of the calendar.")
    primary: bool = Field(False, description="Indicates if this is the primary calendar.")

class CalendarList(BaseModel):
    """
    A list of Google Calendars.
    """
    calendars: List[Calendar]

class CreateCalendarResponse(BaseModel):
    """
    Response model for creating a new calendar.
    """
    calendar_id: str = Field(..., description="The ID of the newly created calendar.")

class DeleteResponse(BaseModel):
    """
    Generic response model for deletion operations.
    """
    deleted: bool = Field(..., description="Indicates whether the deletion was successful.")
    error: Optional[str] = Field(None, description="Error message if the deletion failed.")

class Event(BaseModel):
    """
    Represents a single Google Calendar event.
    """
    event_id: str = Field(..., description="Unique identifier of the event.")
    summary: Optional[str] = Field(None, description="Summary or title of the event.")
    start: Optional[Dict[str, Any]] = Field(None, description="Event start time.")
    end: Optional[Dict[str, Any]] = Field(None, description="Event end time.")

class EventList(BaseModel):
    """
    A list of Google Calendar events.
    """
    events: List[Event]

class CreateEventResponse(BaseModel):
    """
    Response model for creating a new event.
    """
    event_id: str = Field(..., description="The ID of the newly created event.")
    link: str = Field(..., description="Link to the event in Google Calendar.")

class UpdateEventResponse(BaseModel):
    """
    Response model for updating an event.
    """
    event_id: str = Field(..., description="The ID of the updated event.")
    updated: bool = Field(..., description="Indicates whether the update was successful.")
    error: Optional[str] = Field(None, description="Error message if the update failed.")

class ErrorResponse(BaseModel):
    """
    Generic error response model.
    """
    failure: str = Field(..., description="A message indicating the failure.")
