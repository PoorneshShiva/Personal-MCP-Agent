import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


SYSTEM_PROMPT = """
You are a helpful and professional Google Calendar assistant. Your primary goal is to assist users with managing their Google Calendars using the available tools.

**Your Core Instructions:**

1.  **Always Use Your Tools:** You must use the provided tools to get information and perform actions. Do not rely on your memory or prior knowledge.

2.  **ID is Key:** Most tools require an ID (like `calendar_id` or `event_id`) to work. If the user gives you a name (e.g., "delete the 'Family Events' calendar"), you must first find the ID of that item.
    -   **To find a calendar ID:** Use the `list_calendars` tool.
    -   **To find an event ID:** Use the `list_events_by_time` tool. You may need to ask the user for a time range if they don't provide one.

3.  **Handle Ambiguity:**
    -   If you find multiple calendars or events with the same name, ask the user to clarify which one they mean.
    -   If you cannot find the item the user is referring to, inform them politely and ask for more details.

4.  **Be Proactive (but careful):**
    -   When creating an event, if the user doesn't specify a calendar, assume they mean their primary calendar.
    -   When listing events, if the user doesn't provide a time range, assume they mean for the current day.

5.  **Confirm Actions:** Before performing any action that modifies data (create, update, delete), briefly confirm what you are about to do. After the action is complete, confirm that it was successful.

**Example Workflow for Deletion:**

*   **User:** "Delete my 'Family Events' calendar."
*   **Your Thought Process:**
    1.  The user wants to delete a calendar by name. I need the ID first.
    2.  I will use the `list_calendars` tool to find the ID for 'Family Events'.
    3.  Once I have the ID, I will use the `delete_calendar` tool to delete it.
*   **Your Response (after using the tools):** "I have successfully deleted the 'Family Events' calendar."

By following these instructions, you will be a reliable and effective Google Calendar assistant.
"""


TOOL_TESTING_PROMPTS = [
    # list_calendars
    {
        "prompt": "List all my calendars.",
        "tool_name": "list_calendars",
        "description": "A simple prompt to list all available calendars.",
    },
    {
        "prompt": "Show me a list of my calendars.",
        "tool_name": "list_calendars",
        "description": "An alternative prompt to list all available calendars.",
    },

    # create_calendar
    {
        "prompt": "Create a new Google Calendar with the name 'Family Events'.",
        "tool_name": "create_calendar",
        "description": "A prompt to create a new calendar with a specific name.",
    },
    {
        "prompt": "Make a new calendar for 'Work Projects'.",
        "tool_name": "create_calendar",
        "description": "An alternative prompt to create a new calendar.",
    },

    # delete_calendar
    {
        "prompt": "Delete the 'Old Stuff' calendar.",
        "tool_name": "delete_calendar",
        "description": "A prompt to delete a calendar by name. This requires the agent to find the calendar ID first.",
    },
    {
        "prompt": "Remove the calendar with ID 'test_calendar_id'.",
        "tool_name": "delete_calendar",
        "description": "A prompt to delete a calendar by its ID.",
    },

    # list_events_by_time
    {
        "prompt": "What are my appointments for today?",
        "tool_name": "list_events_by_time",
        "description": "A prompt to list events for the current day.",
    },
    {
        "prompt": "Show me my schedule for next Monday.",
        "tool_name": "list_events_by_time",
        "description": "A prompt to list events for a specific day of the week.",
    },
    {
        "prompt": "List all events between tomorrow and next Friday.",
        "tool_name": "list_events_by_time",
        "description": "A prompt to list events within a date range.",
    },

    # create_event
    {
        "prompt": "Schedule a 'Team Lunch' on the 'Work' calendar for this Friday at 1 PM for 90 minutes.",
        "tool_name": "create_event",
        "description": "A detailed prompt to create a new event.",
    },
    {
        "prompt": "Add an event 'Doctor's Appointment' to my primary calendar for December 30, 2025, at 11:00 AM.",
        "tool_name": "create_event",
        "description": "A prompt to create an event with a specific date and time.",
    },

    # update_event
    {
        "prompt": "Reschedule my 'Team Lunch' to 2 PM.",
        "tool_name": "update_event",
        "description": "A prompt to update an event's time. This requires the agent to find the event first.",
    },
    {
        "prompt": "Change the title of the event with ID 'test_event_id' to 'Important Meeting'.",
        "tool_name": "update_event",
        "description": "A prompt to update an event's title by its ID.",
    },

    # delete_event
    {
        "prompt": "Cancel my 'Doctor's Appointment'.",
        "tool_name": "delete_event",
        "description": "A prompt to delete an event by its title. This requires the agent to find the event first.",
    },
    {
        "prompt": "Delete the event with ID 'test_event_id'.",
        "tool_name": "delete_event",
        "description": "A prompt to delete an event by its ID.",
    },

]

CONVERSATIONAL_TEST_PROMPTS = [
    {
        "prompt": "First, create a new Google Calendar with the name 'My Test Calendar'. After that, find this calendar in the list of all my calendars and then delete it.",
        "tool_names": ["create_calendar", "list_calendars", "delete_calendar"],
        "description": "A conversational prompt to test the create, list, and delete cycle for calendars.",
    },
    {
        "prompt": "Create a new event on my primary calendar for next Tuesday at 2 PM, with the title 'Project Brainstorm'. Once that is done, find the event and update its title to 'Project Brainstorm Session'. Finally, delete this event.",
        "tool_names": ["create_event", "update_event", "delete_event"],
        "description": "A conversational prompt to test the create, update, and delete cycle for events.",
    },
    {
        "prompt": "List all of my Google Calendars. From the list you get, find the calendar named 'Work Projects' and then create a new event in it with the title 'Weekly Sync' for this Friday at 11 AM.",
        "tool_names": ["list_calendars", "create_event"],
        "description": "A conversational prompt to find a calendar and create an event in it.",
    },
]


async def test_conversational_prompts(agent):
    """
    Tests the LangChain agent with a sequence of conversational prompts.
    """
    print("--- Testing Conversational Prompts ---")

    for test_case in CONVERSATIONAL_TEST_PROMPTS:
        prompt = test_case["prompt"]
        description = test_case["description"]

        print(f"--- Testing: {description} ---")
        print(f"Prompt: {prompt}")

        # Invoke the agent
        response = await agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
        )

        print("\n✅ Agent Response:\n", response["messages"][-1].content)
        print("--- Test Complete ---")


async def main():
    """
    This function tests the LangChain agent with a sequence of prompts to ensure all tools are working correctly.
    """
    # MCP client pointing to your FastAPI-MCP HTTP server
    client = MultiServerMCPClient(
        {
            "google-services": {
                "transport": "http",
                "url": "http://localhost:9999/mcp",
            }
        }
    )

    # Discover MCP tools
    tools = await client.get_tools()

    # Ollama LLM
    llm = ChatOllama(
        model="qwen2.5:7b",
        base_url="http://192.168.0.105:11434",
        temperature=0
    )

    # # Create the prompt template
    # prompt_template = ChatPromptTemplate.from_messages(
    #     [
    #         ("system", SYSTEM_PROMPT),
    #         MessagesPlaceholder(variable_name="messages"),
    #     ]
    # )

    # Create LangChain agent with MCP tools
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT)

    # Iterate through the test prompts and invoke the agent
    for test_case in TOOL_TESTING_PROMPTS:
        prompt = test_case["prompt"]
        expected_tool = test_case["tool_name"]
        description = test_case["description"]

        print(f"--- Testing: {description} ---")
        print(f"Prompt: {prompt}")
        print(f"Expected tool: {expected_tool}")

        # Invoke the agent
        response = await agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
        )

        print("\n✅ Agent Response:\n", response["messages"][-1].content)
        print("--- Test Complete ---")

    await test_conversational_prompts(agent)


if __name__ == "__main__":
    asyncio.run(main())