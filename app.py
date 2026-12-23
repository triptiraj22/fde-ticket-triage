import json
import os
import sqlite3
import time
from dotenv import load_dotenv
from google import genai
import pandas as pd
import streamlit as st

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

st.title("Support Ticket Auto-Triage")

if not api_key:
    st.error("GEMINI_API_KEY nahi mili. Apni .env file check karo.")
    st.stop()

client = genai.Client(api_key=api_key)

policy = open("policy.txt", "r", encoding="utf-8").read()
uploaded = st.file_uploader("Upload tickets CSV", type=["csv"])

if uploaded and st.button("Run Triage"):
    df = pd.read_csv(uploaded)
    results = []

    for _, row in df.iterrows():
        prompt = f"""
You are a support triage assistant. Use ONLY the policy below.
Policy:
{policy}

Customer Ticket: "{row['customer_text']}"

Return ONLY valid JSON with keys:
- category (Billing / Technical / Refund / Other)
- urgency (High / Medium / Low)
- draft_reply (short polite reply based only on policy)
- needs_human_review (true if policy doesn't cover it or unclear, else false)
"""
        data = None
        for attempt in range(3):
            try:
                resp = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
                data = json.loads(resp.text)
                break
            except Exception as e:
                if attempt < 2:
                    time.sleep(2)
                else:
                    st.error(f"Ticket {row['ticket_id']} error: {e}")
                    data = {
                        "category": "Other",
                        "urgency": "Medium",
                        "draft_reply": "Manual review needed.",
                        "needs_human_review": True,
                    }

        results.append({
            "ticket_id": row["ticket_id"],
            "customer_text": row["customer_text"],
            **data,
        })

    out_df = pd.DataFrame(results)

    conn = sqlite3.connect("tickets.db")
    out_df.to_sql("triaged_tickets", conn, if_exists="replace", index=False)
    conn.close()

    st.dataframe(out_df)
    st.download_button(
        "Download CSV", out_df.to_csv(index=False), "triaged_tickets.csv"
    )