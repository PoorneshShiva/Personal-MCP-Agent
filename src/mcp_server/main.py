"""
Main entry point for the MCP server application.

This module provides a command-line interface (CLI) to start the
MCP server using the Typer library.
"""
import typer
import uvicorn
import yaml

from mcp_server.tools_setup import server
from mcp_server.configuration import config

with open("config.yaml", "r") as f:
    config_data = yaml.safe_load(f)

app = typer.Typer()

@app.command()
def start():
    """
    Starts the MCP server.

    This command initializes and runs the Uvicorn server for the
    FastAPI application, making the MCP tools available via HTTP.
    """
    config.logging.info("Starting MCP server...")
    try:
        uvicorn.run(server, port=config_data["port"])
    except Exception as e:
        config.logging.critical(f"Failed to start MCP server: {e}")

if __name__ == "__main__":
    app()