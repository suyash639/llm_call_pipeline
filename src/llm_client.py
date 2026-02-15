import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


SYSTEM_PROMPT = """You are an expert call analyst. 
Today is 2026-02-12. 

Your task is to extract data from the call transcript into a JSON object.
You MUST strictly follow this exact JSON schema:

{
  "call_id": "string (e.g., 'CALL-0001')",
  "category": "tech_support" | "billing" | "plan_change" | "cancellation" | "privacy" | "other",
  "summary": "string (1-3 sentences)",
  "customer_sentiment": "negative" | "neutral" | "positive" | "mixed",
  "resolution_status": "resolved" | "pending" | "escalated",
  "actions_taken": [
    { "type": "ticket_created" | "technician_scheduled" | "credit_applied" | "plan_activated" | "email_sent" | "sms_sent" | "other", "details": "string" }
  ],
  "followups_required": [
    { "owner": "agent" | "billing_team" | "field_team" | "security_team" | "customer", "due": "YYYY-MM-DD", "details": "string" }
  ],
  "risk_flags": [ "possible_privacy_issue", "customer_churn_risk", "missed_appointment", "billing_dispute", "outage", "none" ],
  "entities": {
    "case_ids": ["string"],
    "plan_prices_inr": [float],
    "time_windows": ["string"],
    "dates": ["YYYY-MM-DD"]
  },
  "confidence": float (between 0.0 and 1.0)
}

Ensure 'call_id' is extracted exactly as it appears in the input (e.g., 'CALL-0001', not '1').
Return ONLY valid JSON.
"""

class LLMClient:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=api_key
        )

    def generate_audit(self, transcript: str, call_id_context: str = "") -> str:

        user_content = f"Call ID: {call_id_context}\n\nTranscript:\n{transcript}"

        response = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content}
            ],
            response_format={"type": "json_object"},
            temperature=0
        )
        return response.choices[0].message.content