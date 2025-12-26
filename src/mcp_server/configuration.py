"""
Handles the configuration and logging setup for the MCP server.

This module defines the Configuration class, which is responsible for
loading the application's configuration from a YAML file and setting up
a centralized logger. A global instance of this class is created to be
used throughout the application.
"""
import logging
import yaml
from pathlib import Path
from datetime import datetime

class Configuration:
    """
    Manages the application's configuration and logging.

    This class loads settings from a 'config.yaml' file, initializes
    the logging system, and provides a single point of access for
    configuration and logging throughout the application.
    """
    def __init__(self, config_path: str = "config.yaml"):
        """
        Initializes the Configuration object.

        Args:
            config_path (str): The path to the configuration file.
        """
        self.config_path = Path(config_path)
        self.config_data = self._load_config()
        self.logging = self._setup_logging()

    def _load_config(self) -> dict:
        """
        Loads the configuration from the YAML file.

        Returns:
            dict: The configuration data.

        Raises:
            FileNotFoundError: If the config file is not found.
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, "r") as f:
            return yaml.safe_load(f)

    def _setup_logging(self) -> logging.Logger:
        """
        Sets up the logging for the application.

        Returns:
            logging.Logger: The configured logger instance.
        """
        log_folder = self.config_data.get("config_folderpath", "logs/app.log")
        
        log_file = Path(f"{log_folder}/log_{datetime.now()}").resolve()
        logging.basicConfig(
            filename=log_file,
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s",
        )

        return logging.getLogger("mcp_server")


# Global instance
config = Configuration()