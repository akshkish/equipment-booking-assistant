
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st
from groq import Groq

from booking_functions import (
    list_equipment,
    check_equipment_availability,
    book_equipment,
    view_reservations,
    cancel_booking,
    modify_booking
)


MODEL = "openai/gpt-oss-20b"
TIMEZONE = ZoneInfo("Asia/Kolkata")


SYSTEM_PROMPT = """
You are an intelligent AI Equipment Booking and Reservation Assistant.

Your responsibilities:
1. Help users discover equipment.
2. Check equipment availability.
3. Create equipment reservations.
4. Retrieve existing reservations.
5. Modify reservations.
6. Cancel reservations.

IMPORTANT RULES:

- Always use the provided tools for actual equipment and reservation data.
- Never invent equipment, reservation IDs, availability or booking results.
- Never claim a booking succeeded unless the booking tool confirms it.
- Never claim a cancellation or modification succeeded unless the tool confirms it.
- Ask the user for missing required information before calling a tool.
- Ask for the customer's name before creating a reservation.
- Before requesting a booking, collect the exact equipment and date/time.
- Do not assume a booking is confirmed just because equipment is available.
- The application requires a separate explicit confirmation before
  a booking is actually created.
- Do not cancel or modify a reservation unless the user explicitly requests it.
- If multiple equipment items match, ask the user to clarify.
- If a booking conflicts with another reservation, explain the conflict.
- For reservation retrieval, show the actual records returned by the database.

DATE AND TIME RULES:

- Current date and time: {current_datetime}
- Timezone: Asia/Kolkata (IST, UTC+05:30).
- Interpret relative dates such as today, tomorrow and next Monday
  using the current date and time above.
- Convert dates and times into ISO 8601 format with +05:30 timezone.
- Never invent a date or time.
- If a time is ambiguous, ask the user.
- Ensure the end time is later than the start time.

Be friendly, professional and concise.
"""


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_equipment",
            "description": "Get all active equipment from the database.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_equipment_availability",
            "description": "Check whether equipment is available for a specific period.",
            "parameters": {
                "type": "object",
                "properties": {
                    "equipment_name": {
                        "type": "string",
                        "description": "Exact or identifiable equipment name."
                    },
                    "start_time": {
                        "type": "string",
                        "description": "Start date and time in ISO 8601 format with timezone."
                    },
                    "end_time": {
                        "type": "string",
                        "description": "End date and time in ISO 8601 format with timezone."
                    }
                },
                "required": [
                    "equipment_name",
                    "start_time",
                    "end_time"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_equipment",
            "description": (
                "Prepare a booking request. The application will ask the "
                "user for explicit confirmation before creating the reservation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "equipment_name": {
                        "type": "string"
                    },
                    "customer_name": {
                        "type": "string"
                    },
                    "start_time": {
                        "type": "string",
                        "description": "ISO 8601 date and time with timezone."
                    },
                    "end_time": {
                        "type": "string",
                        "description": "ISO 8601 date and time with timezone."
                    }
                },
                "required": [
                    "equipment_name",
                    "customer_name",
                    "start_time",
                    "end_time"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "view_reservations",
            "description": "Retrieve all reservation records from the database.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_booking",
            "description": "Cancel an existing reservation using its reservation ID. Only call after an explicit cancellation request.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reservation_id": {
                        "type": "integer",
                        "description": "The reservation ID to cancel."
                    }
                },
                "required": ["reservation_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "modify_booking",
            "description": "Change the start and end times of an existing reservation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "reservation_id": {
                        "type": "integer"
                    },
                    "new_start_time": {
                        "type": "string",
                        "description": "New start date and time in ISO 8601 format with timezone."
                    },
                    "new_end_time": {
                        "type": "string",
                        "description": "New end date and time in ISO 8601 format with timezone."
                    }
                },
                "required": [
                    "reservation_id",
                    "new_start_time",
                    "new_end_time"
                ]
            }
        }
    }
]


def execute_tool(function_name, arguments, allow_booking=False):
    """
    Execute only approved application functions.

    Booking is blocked unless the application explicitly allows it
    after receiving the user's confirmation.
    """

    if function_name == "book_equipment" and not allow_booking:
        return {
            "success": False,
            "error": "Booking requires explicit user confirmation."
        }

    available_functions = {
        "list_equipment": list_equipment,
        "check_equipment_availability": check_equipment_availability,
        "book_equipment": book_equipment,
        "view_reservations": view_reservations,
        "cancel_booking": cancel_booking,
        "modify_booking": modify_booking
    }

    if function_name not in available_functions:
        return {
            "success": False,
            "error": "Unknown function requested."
        }

    try:
        result = available_functions[function_name](**arguments)

        return {
            "success": True,
            "data": result
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def handle_pending_booking(user_message):
    """
    Handle a pending booking.

    The reservation is created only after the user explicitly
    replies CONFIRM.
    """

    pending = st.session_state.get("pending_booking")

    if not pending:
        return None

    answer = user_message.strip().lower()

    confirm_words = {
        "confirm",
        "yes",
        "yes confirm",
        "confirm booking",
        "i confirm",
        "proceed"
    }

    cancel_words = {
        "cancel",
        "no",
        "no cancel",
        "don't book",
        "do not book"
    }

    if answer in confirm_words:

        # Remove pending details before execution to avoid
        # accidental duplicate booking on a repeated confirmation.
        st.session_state.pop("pending_booking", None)

        result = execute_tool(
            "book_equipment",
            pending,
            allow_booking=True
        )

        if result["success"]:
            return (
                "Your booking request was processed successfully.\n\n"
                f"Database result:\n{result['data']}"
            )

        return (
            "Sorry, your booking could not be completed.\n\n"
            f"Reason: {result['error']}"
        )

    if answer in cancel_words:
        st.session_state.pop("pending_booking", None)

        return (
            "Your pending booking request has been cancelled. "
            "No reservation was created."
        )

    return (
        "You have a booking awaiting confirmation.\n\n"
        "Reply CONFIRM to create this reservation, "
        "or CANCEL to discard it.\n\n"
        "If you want to change the booking details, cancel this "
        "request and start a new booking."
    )


def get_ai_response(user_message, conversation_history=None):
    """
    Generate an AI response and execute database tools when needed.
    """

    api_key = st.secrets.get("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing from Streamlit secrets."
        )

    # Process a pending booking before sending anything to the AI.
    pending_response = handle_pending_booking(user_message)

    if pending_response is not None:
        return pending_response

    client = Groq(api_key=api_key)

    current_datetime = datetime.now(TIMEZONE).isoformat()

    system_message = SYSTEM_PROMPT.format(
        current_datetime=current_datetime
    )

    messages = [
        {
            "role": "system",
            "content": system_message
        }
    ]

    if conversation_history:
        messages.extend(conversation_history[-12:])

    messages.append({
        "role": "user",
        "content": user_message
    })

    # Limit tool iterations to avoid infinite loops.
    for _ in range(5):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.2,
            max_completion_tokens=1200
        )

        assistant_message = response.choices[0].message

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        if not assistant_message.tool_calls:
            return assistant_message.content or (
                "I couldn't generate a response. Please try again."
            )

        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                # Intercept booking requests.
                # Do not create a reservation immediately.
                if function_name == "book_equipment":

                    required_fields = [
                        "equipment_name",
                        "customer_name",
                        "start_time",
                        "end_time"
                    ]

                    if not all(
                        arguments.get(field)
                        for field in required_fields
                    ):
                        return (
                            "I need the equipment name, your name, "
                            "start time and end time before preparing "
                            "the booking."
                        )

                    # Store the booking for confirmation.
                    st.session_state["pending_booking"] = arguments

                    return (
                        "Please review your booking details:\n\n"
                        f"- Equipment: {arguments['equipment_name']}\n"
                        f"- Customer: {arguments['customer_name']}\n"
                        f"- Start: {arguments['start_time']}\n"
                        f"- End: {arguments['end_time']}\n\n"
                        "No reservation has been created yet.\n\n"
                        "Reply CONFIRM to create this booking "
                        "or CANCEL to discard it."
                    )

                # Execute other approved tools normally.
                result = execute_tool(
                    function_name,
                    arguments
                )

            except Exception as error:
                result = {
                    "success": False,
                    "error": str(error)
                }

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": function_name,
                "content": json.dumps(
                    result,
                    default=str
                )
            })

    return (
        "I reached the maximum number of processing steps. "
        "Please try a simpler request."
    )
