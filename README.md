# Personal Agent

This project is a personal agent that can help you with your daily tasks. It is built with Python and uses the Google Calendar API to manage your calendar. The agent is exposed as a set of tools via a FastAPI server, which can be used by other applications.

## Features

*   **Google Calendar Management**: List, create, and delete calendars.
*   **Google Calendar Event Management**: List, create, update, and delete events.
*   **RESTful API**: All features are exposed via a RESTful API built with FastAPI.
*   **Configuration Management**: Uses a YAML file for easy configuration.
*   **Logging**: Centralized logging for all important events.

## Getting Started

### Prerequisites

*   **Python 3.12**
*   **uv**: A fast Python package installer. If you don't have it, you can install it visiting `https://docs.astral.sh/uv/getting-started/installation/#installation-methods`.
*   **Google Account**: An active Google account with the Calendar API enabled in your Google Cloud project.

### Installation and Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/PoorneshShiva/Personal-MCP-Agent
    cd mcp_agent
    ```

2.  **Create a virtual environment and install dependencies:**
    This command creates a virtual environment and syncs it with the dependencies specified in `pyproject.toml`.
    ```bash
    uv sync
    ```

3.  **Activate the virtual environment:**
    ```bash
    # Activate on Linux or macOS
    source .venv/bin/activate
    ```
    ```bash
    # Activate on Windows (Command Prompt or PowerShell)
    .\.venv\Scripts\activate
    ```

4.  **Install the project in editable mode:**
    This makes the `start_mcp` command available in your shell.
    ```bash
    uv pip install -e .
    ```

5.  **Configure the application:**
    *   **Google Credentials**: Ensure your `gcp-oauth.keys.json` file is in the project's root directory. This file contains the necessary credentials for Google Calandar API access.
    *   **Configuration File**: Review `config.yaml` to ensure the `port` and `logging` settings are correct for your environment.

6.  **Run the server:**
    Execute the `start_mcp` command to launch the server.
    ```bash
    start_mcp
    ```
    The server will start on the port specified in your `config.yaml`.

## Testing

This project includes a comprehensive test script that verifies all agent tools are functioning correctly.

To run the tests, execute the following command from the root directory:
```bash
python test_codes/test_all_tools.py
```

## Future Scope

*   **Google Sheets, Drive, and Docs Integration**
*   **Support for more Google services like Gmail and Keep**
*   **Natural Language Interface**

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.