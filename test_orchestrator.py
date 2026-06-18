from orchestrator import run_diagnosis
import json
import time

print("=" * 50)
print("TEST 1 — Non-emergency with medications")
print("=" * 50)
start = time.time()
result = run_diagnosis(
    symptoms="mild headache, runny nose, slight cough",
    medications=["aspirin", "ibuprofen"]
)
end = time.time()
print(json.dumps(result["final_response"], indent=2))
print(f"\n⏱ Time taken: {end - start:.2f} seconds")

print("\n" + "=" * 50)
print("TEST 2 — Emergency symptoms")
print("=" * 50)
start = time.time()
result = run_diagnosis(
    symptoms="chest pain radiating to left arm, shortness of breath",
    medications=["aspirin"]
)
end = time.time()
print(json.dumps(result["final_response"], indent=2))
print(f"\n⏱ Time taken: {end - start:.2f} seconds")
