"""
Manages Google Calendar events.

This module provides a class for managing Google Calendar events, including
listing, creating, updating, and deleting events.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from mcp_server.schemas.events_manager import DeleteEventInput, ListEventsByTimeInput, CreateEventInput, UpdateEventInput
from mcp_server.schemas.response_models import (
    Event,
    CreateEventResponse,
    UpdateEventResponse,
    DeleteResponse,
    ErrorResponse,
)
from mcp_server.configuration import config

class GoogleEventsManager:
    """
    Provides methods for managing Google Calendar events.
    """

    def __init__(self, service):
        """
        Initializes the GoogleEventsManager.

        Args:
            service: The Google API client service object.
        """
        self.service = service
    
    def list_events_by_time(
        self,
        ListEventsByTimeInput) -> List[Event]:
        """
        Lists events from a calendar within a specified time range.

        Args:
            ListEventsByTimeInput: An object containing the calendar ID,
                                   start time, end time, and max results.

        Returns:
            A list of dictionaries, each representing an event.
        """
        config.logging.info(f"Listing events for calendar {ListEventsByTimeInput.calendar_id} from {ListEventsByTimeInput.start} to {ListEventsByTimeInput.end}")
        try:
            events = (
                self.service.events()
                .list(
                    calendarId=ListEventsByTimeInput.calendar_id,
                    timeMin=ListEventsByTimeInput.start.isoformat() + "Z",
                    timeMax=ListEventsByTimeInput.end.isoformat() + "Z",
                    singleEvents=True,
                    orderBy="startTime",
                    maxResults=ListEventsByTimeInput.max_results,
                )
                .execute()
            )
            config.logging.debug(f"Found events: {events}")
            return [
                Event(
                    event_id=event["id"],
                    summary=event.get("summary"),
                    start=event["start"],
                    end=event["end"],
                )
                for event in events.get("items", [])
            ]
        except Exception as oops:
            config.logging.error(f"error in list events by time as {oops}")
            return []

    def create_event(
        self,
        event_input: CreateEventInput) -> CreateEventResponse:
        """
        Creates a new event in a calendar.

        Args:
            event_input: An object containing the details for the new event.

        Returns:
            A dictionary containing the ID and link of the new event.
        """
        config.logging.info(f"Creating event '{event_input.title}' in calendar {event_input.calendar_id}")
        try:
            event = {
                "summary": event_input.title,
                "description": event_input.description,
                "start": {
                    "dateTime": event_input.start.isoformat(),
                    "timeZone": event_input.timezone,
                },
                "end": {
                    "dateTime": event_input.end.isoformat(),
                    "timeZone": event_input.timezone,
                },
            }
            created = (
                self.service.events()
                .insert(calendarId=event_input.calendar_id, body=event)
                .execute()
            )
            config.logging.info(f"Event created with id: {created['id']}")
            return CreateEventResponse(
                event_id=created["id"],
                link=created["htmlLink"],
            )
        except Exception as oops:
            config.logging.error(f"error occurred as oops {oops}")
            return CreateEventResponse(event_id="", link="")

    def update_event(
        self,
        event_input: UpdateEventInput) -> UpdateEventResponse:
        """
        Updates an existing event in a calendar.

        Args:
            event_input: An object containing the details to update for the event.

        Returns:
            A dictionary indicating whether the update was successful.
        """
        config.logging.info(f"Updating event {event_input.event_id} in calendar {event_input.calendar_id}")
        try:
            event = (
                self.service.events()
                .get(calendarId=event_input.calendar_id, eventId=event_input.event_id)
                .execute()
            )

            if event_input.title:
                event["summary"] = event_input.title
            if event_input.description:
                event["description"] = event_input.description
            if event_input.start:
                event["start"]["dateTime"] = event_input.start.isoformat()
            if event_input.end:
                event["end"]["dateTime"] = event_input.end.isoformat()

            updated = (
                self.service.events()
                .update(calendarId=event_input.calendar_id, eventId=event_input.event_id, body=event)
                .execute()
            )
            config.logging.info(f"Event {updated['id']} updated successfully.")
            return UpdateEventResponse(
                event_id=updated["id"],
                updated=True,
            )
        except Exception as oops:
            config.logging.error(f"Failed to update event: {oops}")
            return UpdateEventResponse(event_id=event_input.event_id, updated=False, error=str(oops))

    def delete_event(self,
                     event_input: DeleteEventInput) -> DeleteResponse:
        """
        Deletes an event from a calendar.

        Args:
            event_input: An object containing the ID of the event to delete.

        Returns:
            A dictionary indicating whether the deletion was successful.
        """
        config.logging.info(f"Deleting event {event_input.event_id} from calendar {event_input.calendar_id}")
        try:
            self.service.events().delete(
                calendarId=event_input.calendar_id,
                eventId=event_input.event_id,
            ).execute()
            config.logging.info("Event deleted successfully.")
            return DeleteResponse(deleted=True)
        except Exception as oops:
            config.logging.error(f"Failed to delete event: {oops}")
            return DeleteResponse(deleted=False, error=str(oops))
