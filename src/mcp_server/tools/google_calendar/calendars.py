"""
Manages Google Calendar operations.

This module provides classes for managing Google Calendars, including
listing, creating, and deleting calendars. It also includes a high-level
API class that ensures a specific calendar for the AI agent exists.
"""
from datetime import datetime, timedelta
from typing import List, Optional, Union
from pydantic import Field
from mcp_server.schemas.calendar_manager import CreateCalendarInput, DeleteCalendarInput
from mcp_server.schemas.response_models import (
    Calendar,
    CreateCalendarResponse,
    DeleteResponse,
)
from mcp_server.configuration import config
from mcp_server.utils.google_services import GoogleServices
from mcp_server.tools.google_calendar.events import GoogleEventsManager

class GoogleCalendarManager:
    """
    Provides methods for managing Google Calendars.
    """

    def __init__(self, service):
        """
        Initializes the GoogleCalendarManager.

        Args:
            service: The Google API client service object.
        """
        self.service = service

    def list_calendars(self) -> List[Calendar]:
        """
        Lists all calendars available to the authenticated account.

        Returns:
            A list of dictionaries, each representing a calendar.
        """
        config.logging.info("Listing all calendars.")
        try:
            calendars = self.service.calendarList().list().execute()
            config.logging.debug(f"Calendars are: {calendars}")
            return [
                Calendar(
                    id=cal["id"],
                    summary=cal.get("summary"),
                    primary=cal.get("primary", False),
                )
                for cal in calendars.get("items", [])
            ]
        except Exception as e:
            config.logging.error(f"Failed to list calendars: {e}")
            return []


    def create_calendar(
        self,
        calendar_input: CreateCalendarInput) -> CreateCalendarResponse:
        """
        Creates a new Google Calendar.

        Args:
            calendar_input: An object containing the details for the new calendar.

        Returns:
            The ID of the newly created calendar.
        """
        config.logging.info(f"Creating calendar with name: {calendar_input.name}")
        try:
            calendar = {
                "summary": calendar_input.name,
                "description": calendar_input.description,
                "timeZone": calendar_input.timezone,
            }

            created = self.service.calendars().insert(body=calendar).execute()
            config.logging.info(f"Calendar created with id: {created['id']}")
            return CreateCalendarResponse(calendar_id=created["id"])
        except Exception as e:
            config.logging.error(f"Failed to create calendar: {e}")
            return CreateCalendarResponse(calendar_id="")

    def delete_calendar(
        self,
        calendar_input: DeleteCalendarInput) -> DeleteResponse:
        """
        Deletes an existing Google Calendar.

        Args:
            calendar_input: An object containing the ID of the calendar to delete.

        Returns:
            A dictionary indicating whether the deletion was successful.
        """
        config.logging.info(f"Deleting calendar with id: {calendar_input.calendar_id}")
        try:
            self.service.calendars().delete(calendarId=calendar_input.calendar_id).execute()
            config.logging.info("Calendar deleted successfully.")
            return DeleteResponse(deleted=True)
        except Exception as oops:
            msg = f"Failed to delete a google calendar as {oops}"
            config.logging.error(msg)
            return DeleteResponse(deleted=False, error=str(oops))
        

class GoogleCalendarAPI:
    """
    A high-level API for interacting with Google Calendar.

    This class ensures that a specific calendar for the AI agent exists,
    and provides access to the calendar and event managers.
    """
    def __init__(self):
        """
        Initializes the GoogleCalendarAPI.
        """
        config.logging.info("Initializing GoogleCalendarAPI.")
        try:
            service_layer = GoogleServices()
            self.service = service_layer.build_calendar_service()
            self.google_cal_manager = GoogleCalendarManager(self.service)
            self.calendars = self.google_cal_manager.list_calendars()
            calendars = list(filter(lambda x: x.summary == "AI Agent Tasks", self.calendars))
            if len(calendars) == 0:
                config.logging.info("AI Agent Tasks calendar not found, creating one.")
                self.calendar_id = self.google_cal_manager.create_calendar(
                            CreateCalendarInput(
                                name="AI Agent Tasks",
                                description="Events created by my MCP agent"
                            )
                ).calendar_id
            else:
                self.calendar_id = calendars[0].id
            
            self.events = GoogleEventsManager(
                self.service
            )
            config.logging.info("GoogleCalendarAPI initialized successfully.")
        except Exception as e:
            config.logging.critical(f"Failed to initialize GoogleCalendarAPI: {e}")
            raise
