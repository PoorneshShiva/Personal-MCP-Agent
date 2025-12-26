"""
Handles authentication and service building for Google services.

This module provides a class to manage the authentication flow for
Google APIs and build service objects for interacting with them.
"""
import os
import yaml
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from mcp_server.configuration import config as app_config

# Load the YAML config
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

# Access the credentials path
CREDENTIALS_PATH = config["credentials_path"]
TOKEN_PATH = config["token_path"]

class GoogleServices:
    """
    Manages authentication and service building for Google APIs.
    """
    def __init__(
        self,
        timezone: str = "Asia/Kolkata"):
        """
        Initializes the GoogleServices object.

        Args:
            timezone (str): The default timezone to use for requests.
        """
        self.credentials_path = CREDENTIALS_PATH
        self.token_path = TOKEN_PATH
        self.timezone = timezone

    def build_calendar_service(self):
        """
        Builds the Google Calendar service object.

        This method handles the OAuth 2.0 flow, including refreshing
        tokens and running a local server for initial authorization.

        Returns:
            A Google API client service object for the Calendar API.
        """
        app_config.logging.info("Building Google Calendar service.")
        creds = None
        SCOPES = ["https://www.googleapis.com/auth/calendar"]
        try:
            if os.path.exists(self.token_path):
                app_config.logging.info("Loading credentials from token file.")
                creds = Credentials.from_authorized_user_file(
                    self.token_path, SCOPES
                )

            if creds and creds.expired and creds.refresh_token:
                app_config.logging.info("Refreshing expired credentials.")
                creds.refresh(Request())
            
            if not creds or not creds.valid:
                app_config.logging.info("No valid credentials found, running local server for authorization.")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, SCOPES
                )
                creds = flow.run_local_server(port=0)

                with open(self.token_path, "w") as token:
                    token.write(creds.to_json())
                app_config.logging.info("Credentials saved to token file.")
            
            service = build("calendar", "v3", credentials=creds)
            app_config.logging.info("Google Calendar service built successfully.")
            return service
        except Exception as e:
            app_config.logging.critical(f"Failed to build Google Calendar service: {e}")
            raise
