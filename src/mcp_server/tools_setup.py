"""
Sets up the FastAPI server and mounts the MCP tools.

This module initializes the FastAPI application, creates instances of the
Google Calendar and Events managers, and defines the API endpoints for
interacting with them. It also configures and mounts the FastApiMCP
to expose the tools.
"""
from fastapi import FastAPI
from fastapi_mcp import FastApiMCP

from mcp_server.tools.google_calendar.events import GoogleEventsManager
from mcp_server.utils.google_services import GoogleServices
from mcp_server.tools.google_calendar.calendars import GoogleCalendarManager
from mcp_server.schemas.calendar_manager import CreateCalendarInput, DeleteCalendarInput
from mcp_server.schemas.events_manager import (DeleteEventInput,
             ListEventsByTimeInput, CreateEventInput,
             UpdateEventInput)
from mcp_server.schemas.response_models import (
    CalendarList,
    CreateCalendarResponse,
    DeleteResponse,
    EventList,
    CreateEventResponse,
    UpdateEventResponse,
    ErrorResponse,
)
from mcp_server.configuration import config

# Initialize the service and managers
config.logging.info("Initializing Google Services and managers.")
try:
    google_services = GoogleServices()
    calendar_service = google_services.build_calendar_service()
    calendar_manager = GoogleCalendarManager(calendar_service)
    event_manager = GoogleEventsManager(calendar_service)
    config.logging.info("Google Services and managers initialized successfully.")
except Exception as oops:
    config.logging.critical(f"Failed to initialize Google Services: {oops}")
    raise

server = FastAPI(
    title="MCP Server for Google Services",
    description="This server provides tools for managing Google Calendar.",
    version="1.0.0"
)


@server.get("/calendars/",
            operation_id="list_calendars",
            summary="List all calendars",
            response_model=CalendarList)
def list_calendars():
    """
    Retrieves a list of all calendars associated with the authenticated
    Google account.
    """
    config.logging.info("Listing all calendars.")
    try:
        all_calendars = calendar_manager.list_calendars()
        config.logging.debug(f"Found calendars: {all_calendars}")
        return {"calendars": all_calendars}
    except Exception as oops:
        config.logging.error(f"Failed to list calendars:  {oops}")
        return {"error": str(oops)}

@server.post("/create-calendars/", operation_id="create_calendar",
             summary="Create a new Google Calendar",
             response_model=CreateCalendarResponse)
def create_calendar(input: CreateCalendarInput):
    """
    Use this tool to create a new Google Calendar, which is a container for events. You can specify a name, description, and timezone for the new calendar.
    """
    config.logging.info(f"Creating calendar with name: {input.name}")
    try:
        calendar_id = calendar_manager.create_calendar(input)
        config.logging.info(f"Calendar created with id: {calendar_id}")
        return calendar_id
    except Exception as oops:
        config.logging.error(f"Failed to create calendar:  {oops}")
        return {"error": str(oops)}


@server.post("/delete-calendar/", operation_id="delete_calendar",
             summary="Delete a calendar",
             response_model=DeleteResponse)
def delete_calendar(input: DeleteCalendarInput):
    """
    Permanently deletes the calendar with the specified ID.
    """
    config.logging.info(f"Deleting calendar with id: {input.calendar_id}")
    try:
        result = calendar_manager.delete_calendar(input)
        return result
    except Exception as oops:
        config.logging.error(f"Failed to delete calendar:  {oops}")
        return {"error": str(oops)}


@server.post(
    "/events/list-by-time/",
    operation_id="list_events_by_time",
    summary="List events within a given time range",
    response_model=EventList
)
def list_events_by_time(input: ListEventsByTimeInput):
    """
    Lists events from a specified calendar within a given time range.
    """
    config.logging.info("Listing events by time.")
    try:
        events = event_manager.list_events_by_time(input)
        return {"events": events}
    except Exception as oops:
        config.logging.error(f"Error listing events by time: {oops}")
        return {"failed": "yes"}
    
    

@server.post(
    "/events/create/",
    operation_id="create_event",
    summary="Create a new event in a Google Calendar",
    response_model=CreateEventResponse
)
def create_event(input: CreateEventInput):
    """
    Use this tool to create a new event in a specific Google Calendar. You must provide the calendar ID, title, start time, and end time for the event.
    """
    config.logging.info(f"Creating event with title: {input.title}")
    try:
        return event_manager.create_event(input)
    except Exception as oops:
        config.logging.error(f"Failed to create event:  {oops}")
        return {"error": str(oops)}

@server.post(
    "/events/update/",
    operation_id="update_event",
    summary="Update an existing calendar event",
    response_model=UpdateEventResponse
)
def update_event(input: UpdateEventInput):
    """
    Updates an existing event in the specified calendar.
    """
    config.logging.info(f"Updating event with id: {input.event_id}")
    try:
        return event_manager.update_event(input)
    except Exception as oops:
        config.logging.error(f"Failed to update event:  {oops}")
        return {"error": str(oops)}

@server.post(
    "/events/delete/",
    operation_id="delete_event",
    summary="Delete a calendar event",
    response_model=DeleteResponse
)
def delete_event(input: DeleteEventInput):
    """
    Deletes an event from the specified calendar.
    """
    config.logging.info(f"Deleting event with id: {input.event_id}")
    try:
        return event_manager.delete_event(input)
    except Exception as oops:
        config.logging.error(f"Error deleting event: {oops}")
        return {"failed": "yes"}


mcp = FastApiMCP(server, include_operations=["get_namespace_info",
                    "list_events_by_time",
                    "create_event", "update_event",
                    "delete_event", "list_calendars",
                    "create_calendar", "delete_calendar"])
mcp.mount_http()
mcp.setup_server()
config.logging.info("MCP server setup complete.")