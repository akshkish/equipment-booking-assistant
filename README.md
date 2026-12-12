# 📦 EquipAI

**An AI-powered assistant for booking and managing equipment reservations through natural conversation.**

Built with Python, Streamlit, Groq LLM and PostgreSQL.

[🚀 Live Demo](https://equipai-akshaya.streamlit.app/) · [GitHub Repository](https://github.com/akshkish/equipment-booking-assistant)

---

## Overview

EquipAI lets users check equipment availability, create reservations, view bookings, modify them and cancel them by simply chatting. The assistant interprets each request and uses LLM tool/function calling to read from and write to a PostgreSQL database. An interactive dashboard shows inventory and booking statistics, and the interface supports **Dark and Light modes**.

## Features

- **AI chatbot** that understands natural-language booking requests
- **Availability checks** against real PostgreSQL records
- **Create reservations** for a chosen date and time slot, with explicit user confirmation
- **View, modify and cancel** existing reservations
- **Double-booking prevention** for overlapping confirmed reservations
- **Interactive dashboard** with inventory, reservations and booking statistics
- **Dark and Light themes**

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python |
| Frontend | Streamlit |
| LLM | Groq API (`openai/gpt-oss-20b`) |
| Database | PostgreSQL (hosted on Neon) |
| DB connectivity | psycopg2 |
| Data handling | Pandas |
| Configuration | Streamlit Secrets |
| Deployment | Streamlit Community Cloud |

## How It Works

1. The user sends a request through the Streamlit chat interface.
2. The Groq-hosted LLM interprets the request and selects the appropriate tool.
3. The app runs the matching Python function.
4. The function reads from or writes to PostgreSQL.
5. The result is returned to the user in the chat.

New reservations are only written to the database after the user confirms them.

## Project Structure

```text
equipment-booking-assistant/
├── main.py                    # Streamlit app and dashboard
├── ai_assistant.py            # Chatbot and LLM tool calling
├── booking_functions.py       # Equipment and reservation operations
├── database.py                # PostgreSQL connection and queries
├── requirements.txt           # Dependencies
├── test_ai.py                 # AI assistant tests
├── test_booking_functions.py  # Booking function tests
├── test_database.py           # Database tests
├── .gitignore                 # Excludes secrets and unnecessary files
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/akshkish/equipment-booking-assistant.git
cd equipment-booking-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure credentials

Create `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "your_groq_api_key"
DATABASE_URL = "your_postgresql_connection_url"
```

> Never commit this file or expose your keys in a public repository.

### 5. Run the app

```bash
streamlit run main.py
```

Open [http://localhost:8501](http://localhost:8501).

On first run, the app creates the required tables and inserts sample equipment if the equipment table is empty. Make sure your PostgreSQL database is reachable before starting.

## Usage

Open the **AI Assistant** page and type a request, for example:

- "Show me all available equipment."
- "Is a laptop available tomorrow?"
- "Check camera availability on 15 December from 10 AM to 2 PM."
- "Book a projector for tomorrow from 9 AM to 12 PM."
- "Show my existing reservations."
- "Modify reservation ID 1 to a different time."
- "Cancel reservation ID 1."

Before creating a booking, the assistant shows the details and asks you to confirm. Use the **Dashboard**, **Equipment Inventory** and **Reservations** pages to browse data and statistics.

## Database Design

**Equipment**
- Equipment ID
- Name
- Category
- Availability-related information

**Reservations**
- Reservation ID
- Equipment ID
- User information
- Start and end date/time
- Status (`confirmed` or `cancelled`)

## Double-Booking Prevention

Before creating or modifying a booking, the app checks existing confirmed reservations. Two reservations for the same equipment overlap when:

```text
Existing Start < New End  AND  Existing End > New Start
```

Database transaction locking is used during booking operations to help prevent concurrent requests from reserving the same equipment for overlapping slots. Cancelled reservations do not block future bookings.

## Security

- API keys and database credentials are kept out of the source code.
- `.gitignore` excludes sensitive configuration files.
- Database operations use parameterized SQL queries.
- Bookings require explicit user confirmation.
- Availability is validated before any reservation is created or changed.

For production use, add authentication and user-level access control before exposing real customer or reservation data.

## Deployment

Deployed on **Streamlit Community Cloud**: https://equipai-akshaya.streamlit.app/

## Roadmap

- User authentication and role-based access
- Email notifications for confirmations and cancellations
- Reservation analytics and equipment usage reports
- Calendar-based reservation management
- Improved conversational context and multi-user support

## Author

**Akshaya** · [GitHub](https://github.com/akshkish)

*Developed as an AI/ML Developer recruitment practical assignment, demonstrating natural-language interaction, LLM tool calling, database integration and equipment reservation management.*
