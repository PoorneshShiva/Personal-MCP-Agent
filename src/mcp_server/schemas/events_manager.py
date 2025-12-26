"""
Pydantic models for Google Calendar event management.

This module defines the data structures for creating, listing, updating,
and deleting Google Calendar events using Pydantic for data validation.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class DeleteEventInput(BaseModel):
    """
    Input model for deleting a Google Calendar event.
    """
    calendar_id: str = Field(
        ...,
        description="Unique identifier of the calendar"
    )
    event_id: str = Field(
        ...,
        description="Unique identifier of the event to delete"
    )


class ListEventsByTimeInput(BaseModel):
    """
    Input model for listing Google Calendar events within a time range.
    """
    calendar_id: str = Field(
        ...,
        description="Unique identifier of the calendar"
    )
    start: datetime = Field(
        ...,
        description="Start datetime (ISO 8601) for filtering events"
    )
    end: datetime = Field(
        ...,
        description="End datetime (ISO 8601) for filtering events"
    )
    max_results: Optional[int] = Field(
        default=50,
        description="Maximum number of events to return"
    )


class CreateEventInput(BaseModel):
    """
    Input model for creating a new Google Calendar event.
    """
    calendar_id: str = Field(
        ...,
        description="Unique identifier of the calendar"
    )
    title: str = Field(
        ...,
        description="Title of the event"
    )
    start: datetime = Field(
        ...,
        description="Event start datetime (ISO 8601)"
    )
    end: datetime = Field(
        ...,
        description="Event end datetime (ISO 8601)"
    )
    timezone: Optional[str] = Field(
        default="Asia/Kolkata",
        description="Time zone of the event (IANA format)"
    )
    description: Optional[str] = Field(
        default=None,
        description="Optional event description"
    )


class UpdateEventInput(BaseModel):
    """
    Input model for updating an existing Google Calendar event.
    """
    calendar_id: str = Field(
        ...,
        description="Unique identifier of the calendar"
    )
    event_id: str = Field(
        ...,
        description="Unique identifier of the event"
    )
    title: Optional[str] = Field(
        default=None,
        description="Updated title of the event"
    )
    start: Optional[datetime] = Field(
        default=None,
        description="Updated start datetime (ISO 8601)"
    )
    end: Optional[datetime] = Field(
        default=None,
        description="Updated end datetime (ISO 8601)"
    )
    description: Optional[str] = Field(
        default=None,
        description="Updated event description"
    )