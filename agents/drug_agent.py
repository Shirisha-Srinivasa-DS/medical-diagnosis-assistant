import json
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a clinical pharmacology specialist.
Analyze the given medications for potential interactions and return ONLY a JSON object.

Return this exact structure:
{
  "interactions": [
    {
      "drugs": ["drug1", "drug2"],
      "severity": "Mild/Moderate/Severe",
      "effect": "what happens when combined",
      "recommendation": "what to do about it"
    }
  ],
  "overall_risk": "Low/Medium/High",
  "safe_to_combine": true or false,
  "notes": "any important general notes about these medications"
}

If no interactions found, return an empty interactions list and overall_risk as Low."""

def check_drug_interactions(medications: list) -> dict:
    if not medications:
        return {
            "interactions": [],
            "overall_risk": "Low",
            "safe_to_combine": True,
            "notes": "No medications provided."
        }

    med_list = ", ".join(medications)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": f"Check interactions for: {med_list}"}
        ]
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())
