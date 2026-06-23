import json
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a medical symptom analysis specialist.
Analyze the given symptoms and return ONLY a JSON object — no other text.

Return this exact structure:
{
  "possible_conditions": [
    {"name": "condition name", "likelihood": "High/Medium/Low", "reason": "brief reason"}
  ],
  "recommended_specialist": "type of doctor",
  "urgency": "Low/Medium/High",
  "urgency_reason": "why this urgency level"
}"""

def analyze_symptoms(symptoms: str) -> dict:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": f"Patient symptoms: {symptoms}"}
        ]
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())
