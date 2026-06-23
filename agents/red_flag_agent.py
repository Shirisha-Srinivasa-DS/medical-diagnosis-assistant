import json
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are an emergency medicine specialist.
Your ONLY job is to scan symptoms for life-threatening red flags.

Red flags include but are not limited to:
- Chest pain with shortness of breath (possible heart attack)
- Sudden severe headache (possible stroke or brain bleed)
- Difficulty breathing or choking
- Uncontrolled bleeding
- Loss of consciousness
- Stroke symptoms: face drooping, arm weakness, speech difficulty
- Severe allergic reaction (throat swelling, hives + breathing trouble)
- Suicidal ideation

Return ONLY a JSON object with this exact structure:
{
  "is_emergency": true or false,
  "red_flags_found": ["list of specific red flags detected"],
  "emergency_message": "urgent instruction if emergency, empty string if not",
  "call_emergency_services": true or false
}"""

def check_red_flags(symptoms: str) -> dict:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": f"Scan for red flags: {symptoms}"}
        ]
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())
