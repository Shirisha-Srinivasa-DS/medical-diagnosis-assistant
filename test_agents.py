from agents.symptom_agent import analyze_symptoms
from agents.drug_agent import check_drug_interactions
from agents.red_flag_agent import check_red_flags
import json

print("=" * 50)
print("TEST 1 — Symptom Analyzer")
print("=" * 50)
result = analyze_symptoms("persistent headache, fever 39°C, stiff neck")
print(json.dumps(result, indent=2))

print("\n" + "=" * 50)
print("TEST 2 — Drug Interaction Checker")
print("=" * 50)
result = check_drug_interactions(["warfarin", "aspirin", "ibuprofen"])
print(json.dumps(result, indent=2))

print("\n" + "=" * 50)
print("TEST 3 — Red Flag Detector (non-emergency)")
print("=" * 50)
result = check_red_flags("mild headache and runny nose")
print(json.dumps(result, indent=2))

print("\n" + "=" * 50)
print("TEST 4 — Red Flag Detector (emergency)")
print("=" * 50)
result = check_red_flags("chest pain radiating to left arm, shortness of breath, sweating")
print(json.dumps(result, indent=2))
