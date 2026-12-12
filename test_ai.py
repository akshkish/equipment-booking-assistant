
from ai_assistant import get_ai_response

print("Testing Groq AI integration...")

try:
    response = get_ai_response(
        "Show me all the equipment available in the inventory."
    )

    print("\nAI RESPONSE:")
    print(response)

    print("\nSUCCESS: Groq AI integration is working!")

except Exception as error:
    print("\nERROR:")
    print(error)
