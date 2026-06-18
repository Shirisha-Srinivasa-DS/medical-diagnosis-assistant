import asyncio
from typing import TypedDict
from agents.symptom_agent import analyze_symptoms
from agents.drug_agent import check_drug_interactions
from agents.red_flag_agent import check_red_flags

class DiagnosisState(TypedDict):
    symptoms: str
    medications: list
    red_flag_result: dict
    symptom_result: dict
    drug_result: dict
    final_response: dict
    is_emergency: bool

async def run_symptom_agent(state: DiagnosisState) -> dict:
    result = await asyncio.to_thread(analyze_symptoms, state["symptoms"])
    return result

async def run_drug_agent(state: DiagnosisState) -> dict:
    result = await asyncio.to_thread(check_drug_interactions, state["medications"])
    return result

async def run_parallel_agents(state: DiagnosisState) -> DiagnosisState:
    symptom_result, drug_result = await asyncio.gather(
        run_symptom_agent(state),
        run_drug_agent(state)
    )
    state["symptom_result"] = symptom_result
    state["drug_result"] = drug_result
    return state

def run_diagnosis(symptoms: str, medications: list) -> DiagnosisState:
    state: DiagnosisState = {
        "symptoms": symptoms,
        "medications": medications,
        "red_flag_result": {},
        "symptom_result": {},
        "drug_result": {},
        "final_response": {},
        "is_emergency": False
    }

    # Step 1 — Sequential: red flag check first
    print("🔍 Checking for red flags...")
    state["red_flag_result"] = check_red_flags(symptoms)
    state["is_emergency"] = state["red_flag_result"]["is_emergency"]

    # Step 2 — If emergency stop here
    if state["is_emergency"]:
        print("🚨 Emergency detected! Stopping pipeline.")
        state["final_response"] = {
            "is_emergency": True,
            "emergency_message": state["red_flag_result"]["emergency_message"],
            "red_flags": state["red_flag_result"]["red_flags_found"]
        }
        return state

    # Step 3 — Parallel: run symptom + drug agents simultaneously
    print("⚡ Running symptom and drug agents in parallel...")
    state = asyncio.run(run_parallel_agents(state))

    # Step 4 — Combine all results
    print("✅ Combining results...")
    state["final_response"] = {
        "is_emergency": False,
        "conditions": state["symptom_result"]["possible_conditions"],
        "specialist": state["symptom_result"]["recommended_specialist"],
        "urgency": state["symptom_result"]["urgency"],
        "urgency_reason": state["symptom_result"]["urgency_reason"],
        "drug_interactions": state["drug_result"]["interactions"],
        "drug_risk": state["drug_result"]["overall_risk"],
        "safe_to_combine": state["drug_result"]["safe_to_combine"]
    }

    return state
