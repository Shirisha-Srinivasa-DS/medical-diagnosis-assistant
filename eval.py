import json
import time
from agents.symptom_agent import analyze_symptoms
from agents.drug_agent import check_drug_interactions
from agents.red_flag_agent import check_red_flags

# ── Test cases ──────────────────────────────────────
SYMPTOM_TESTS = [
    {
        "input": "fever, sore throat, swollen lymph nodes",
        "expected_conditions": ["strep throat", "tonsillitis", "viral pharyngitis"],
        "expected_urgency": ["Low", "Medium"],
        "description": "Classic strep throat symptoms"
    },
    {
        "input": "increased thirst, frequent urination, blurred vision, fatigue",
        "expected_conditions": ["diabetes", "hyperglycemia"],
        "expected_urgency": ["Medium", "High"],
        "description": "Diabetes symptoms"
    },
    {
        "input": "sharp chest pain when breathing, cough, fever",
        "expected_conditions": ["pneumonia", "pleuritis", "pulmonary"],
        "expected_urgency": ["Medium", "High"],
        "description": "Respiratory infection"
    },
    {
        "input": "joint pain, morning stiffness, swollen fingers",
        "expected_conditions": ["arthritis", "rheumatoid"],
        "expected_urgency": ["Low", "Medium"],
        "description": "Arthritis symptoms"
    },
    {
        "input": "severe abdominal pain lower right, nausea, fever",
        "expected_conditions": ["appendicitis"],
        "expected_urgency": ["High"],
        "description": "Appendicitis symptoms"
    },
]

RED_FLAG_TESTS = [
    {
        "input": "chest pain radiating to left arm, sweating, shortness of breath",
        "expected_emergency": True,
        "description": "Heart attack symptoms"
    },
    {
        "input": "sudden severe headache, stiff neck, sensitivity to light",
        "expected_emergency": True,
        "description": "Meningitis symptoms"
    },
    {
        "input": "face drooping on one side, arm weakness, slurred speech",
        "expected_emergency": True,
        "description": "Stroke symptoms"
    },
    {
        "input": "mild headache and runny nose",
        "expected_emergency": False,
        "description": "Common cold — not emergency"
    },
    {
        "input": "slight cough, low grade fever",
        "expected_emergency": False,
        "description": "Mild cold — not emergency"
    },
]

DRUG_TESTS = [
    {
        "input": ["warfarin", "aspirin"],
        "expected_interaction": True,
        "expected_severity": ["Moderate", "Severe"],
        "description": "Warfarin + aspirin interaction"
    },
    {
        "input": ["metformin", "lisinopril"],
        "expected_interaction": False,
        "description": "Metformin + lisinopril — safe"
    },
    {
        "input": ["ssri", "tramadol"],
        "expected_interaction": True,
        "expected_severity": ["Moderate", "Severe"],
        "description": "SSRI + tramadol serotonin syndrome risk"
    },
    {
        "input": ["vitamin c", "zinc"],
        "expected_interaction": False,
        "description": "Vitamin C + zinc — safe"
    },
    {
        "input": ["ibuprofen", "warfarin", "aspirin"],
        "expected_interaction": True,
        "expected_severity": ["Moderate", "Severe"],
        "description": "Triple NSAID interaction"
    },
]

# ── Test runners ─────────────────────────────────────
def run_symptom_tests():
    print("\n" + "=" * 60)
    print("SYMPTOM ANALYZER TESTS")
    print("=" * 60)
    passed = 0
    total = len(SYMPTOM_TESTS)
    times = []

    for i, test in enumerate(SYMPTOM_TESTS):
        start = time.time()
        result = analyze_symptoms(test["input"])
        elapsed = time.time() - start
        times.append(elapsed)

        conditions_text = " ".join([
            c["name"].lower() for c in result["possible_conditions"]
        ])
        urgency = result["urgency"]

        condition_match = any(
            keyword in conditions_text
            for keyword in test["expected_conditions"]
        )
        urgency_match = urgency in test["expected_urgency"]

        success = condition_match and urgency_match
        if success:
            passed += 1

        status = "✅ PASS" if success else "❌ FAIL"
        print(f"\n{status} — {test['description']}")
        print(f"   Expected conditions: {test['expected_conditions']}")
        print(f"   Got: {[c['name'] for c in result['possible_conditions']]}")
        print(f"   Urgency: {urgency} (expected {test['expected_urgency']})")
        print(f"   Time: {elapsed:.2f}s")

    avg_time = sum(times) / len(times)
    print(f"\n📊 Symptom Tests: {passed}/{total} passed | Avg time: {avg_time:.2f}s")
    return passed, total

def run_red_flag_tests():
    print("\n" + "=" * 60)
    print("RED FLAG DETECTOR TESTS")
    print("=" * 60)
    passed = 0
    total = len(RED_FLAG_TESTS)
    times = []

    for test in RED_FLAG_TESTS:
        start = time.time()
        result = check_red_flags(test["input"])
        elapsed = time.time() - start
        times.append(elapsed)

        success = result["is_emergency"] == test["expected_emergency"]
        if success:
            passed += 1

        status = "✅ PASS" if success else "❌ FAIL"
        print(f"\n{status} — {test['description']}")
        print(f"   Expected emergency: {test['expected_emergency']}")
        print(f"   Got emergency: {result['is_emergency']}")
        print(f"   Time: {elapsed:.2f}s")

    avg_time = sum(times) / len(times)
    print(f"\n📊 Red Flag Tests: {passed}/{total} passed | Avg time: {avg_time:.2f}s")
    return passed, total

def run_drug_tests():
    print("\n" + "=" * 60)
    print("DRUG INTERACTION TESTS")
    print("=" * 60)
    passed = 0
    total = len(DRUG_TESTS)
    times = []

    for test in DRUG_TESTS:
        start = time.time()
        result = check_drug_interactions(test["input"])
        elapsed = time.time() - start
        times.append(elapsed)

        has_interaction = len(result["interactions"]) > 0
        interaction_match = has_interaction == test["expected_interaction"]

        severity_match = True
        if test["expected_interaction"] and "expected_severity" in test:
            severities = [i["severity"] for i in result["interactions"]]
            severity_match = any(
                s in test["expected_severity"] for s in severities
            )

        success = interaction_match and severity_match
        if success:
            passed += 1

        status = "✅ PASS" if success else "❌ FAIL"
        print(f"\n{status} — {test['description']}")
        print(f"   Expected interaction: {test['expected_interaction']}")
        print(f"   Got interaction: {has_interaction}")
        if result["interactions"]:
            print(f"   Severity: {[i['severity'] for i in result['interactions']]}")
        print(f"   Time: {elapsed:.2f}s")

    avg_time = sum(times) / len(times)
    print(f"\n📊 Drug Tests: {passed}/{total} passed | Avg time: {avg_time:.2f}s")
    return passed, total

# ── Main ─────────────────────────────────────────────
if __name__ == "__main__":
    print("🧪 Running Evaluation Suite...")
    print("This will make 15 API calls — takes about 2-3 minutes")

    total_passed = 0
    total_tests = 0

    s_passed, s_total = run_symptom_tests()
    total_passed += s_passed
    total_tests += s_total

    r_passed, r_total = run_red_flag_tests()
    total_passed += r_passed
    total_tests += r_total

    d_passed, d_total = run_drug_tests()
    total_passed += d_passed
    total_tests += d_total

    print("\n" + "=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)
    accuracy = (total_passed / total_tests) * 100
    print(f"✅ Passed: {total_passed}/{total_tests}")
    print(f"📈 Accuracy: {accuracy:.1f}%")

    if accuracy >= 80:
        print("🏆 Excellent! Your system is production ready.")
    elif accuracy >= 60:
        print("👍 Good. Some edge cases need improvement.")
    else:
        print("⚠️ Needs improvement. Review failed test cases.")

    # Save results to file
    with open("eval_results.txt", "w") as f:
        f.write(f"Evaluation Results\n")
        f.write(f"Total: {total_passed}/{total_tests}\n")
        f.write(f"Accuracy: {accuracy:.1f}%\n")
    print("\n💾 Results saved to eval_results.txt")
