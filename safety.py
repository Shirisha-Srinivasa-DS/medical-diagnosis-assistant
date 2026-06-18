import time
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    filename='diagnosis_log.txt',
    level=logging.INFO,
    format='%(asctime)s — %(message)s'
)

# Rate limiting — max 10 requests per minute
request_timestamps = []
MAX_REQUESTS_PER_MINUTE = 10
MAX_INPUT_LENGTH = 500
MIN_INPUT_LENGTH = 10

NONSENSE_KEYWORDS = [
    "test", "asdf", "qwerty", "hello", "hi", "hey",
    "123", "abc", "nothing", "idk"
]

def validate_input(symptoms: str) -> tuple[bool, str]:
    """Returns (is_valid, error_message)"""

    # Check length
    if len(symptoms.strip()) < MIN_INPUT_LENGTH:
        return False, "Please describe your symptoms in more detail (at least 10 characters)."

    if len(symptoms.strip()) > MAX_INPUT_LENGTH:
        return False, f"Input too long. Please keep symptoms under {MAX_INPUT_LENGTH} characters."

    # Check for nonsense
    lower = symptoms.lower().strip()
    if lower in NONSENSE_KEYWORDS:
        return False, "Please enter real symptoms for accurate analysis."

    # Check for numbers only
    if symptoms.strip().isdigit():
        return False, "Please describe your symptoms in words."

    return True, ""

def check_rate_limit() -> tuple[bool, str]:
    """Returns (is_allowed, error_message)"""
    global request_timestamps

    now = time.time()
    # Keep only last 60 seconds
    request_timestamps = [t for t in request_timestamps if now - t < 60]

    if len(request_timestamps) >= MAX_REQUESTS_PER_MINUTE:
        return False, "Too many requests. Please wait a minute before trying again."

    request_timestamps.append(now)
    return True, ""

def log_query(symptoms: str, is_emergency: bool):
    """Log query for audit trail"""
    logging.info(f"QUERY | emergency={is_emergency} | symptoms={symptoms[:50]}...")

def get_disclaimer() -> str:
    return """
⚠️ **Important Medical Disclaimer**
This tool is for **educational purposes only** and does not constitute medical advice.
Always consult a qualified healthcare professional for diagnosis and treatment.
In case of emergency, call **911** immediately.
"""
