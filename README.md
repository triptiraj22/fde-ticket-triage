# Support Ticket Auto-Triage & RAG Tool
Internal customer-support triage tool built with Python, Streamlit, SQLite, and Gemini API.

## Features
- CSV upload for messy customer support tickets
- Policy-grounded classification (`category`, `urgency`, `draft_reply`, `needs_human_review`)
- 3-attempt retry logic with human-in-the-loop fallback for transient API errors
- SQLite storage (`tickets.db`) and one-click CSV export

## How to Run
pip install streamlit pandas google-genai python-dotenv
# Add GEMINI_API_KEY=your_key to .env
python -m streamlit run app.py