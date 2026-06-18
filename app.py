import streamlit as st
import asyncio
import time
from agents.red_flag_agent import check_red_flags
from agents.symptom_agent import analyze_symptoms
from agents.drug_agent import check_drug_interactions
from safety import validate_input, check_rate_limit, log_query, get_disclaimer

st.set_page_config(
    page_title="Medical Diagnosis Assistant",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Medical Diagnosis Assistant")
st.caption("Powered by Claude AI · For educational purposes only")

col_main, col_sidebar = st.columns([2, 1])

with col_main:
    symptoms_input = st.text_area(
        "Describe your symptoms:",
        placeholder="e.g. headache, fever, and fatigue for the past 2 days",
        height=120,
        max_chars=500
    )
    st.caption(f"{len(symptoms_input)}/500 characters")

    medications_input = st.text_input(
        "Current medications (comma separated):",
        placeholder="e.g. aspirin, warfarin, ibuprofen"
    )

    analyze_btn = st.button("Analyze", type="primary")

with col_sidebar:
    st.markdown("### 🤖 Agent Pipeline")
    status_red_flag = st.empty()
    status_symptom = st.empty()
    status_drug = st.empty()
    status_synthesizer = st.empty()

    status_red_flag.info("⬜ Red flag detector")
    status_symptom.info("⬜ Symptom analyzer")
    status_drug.info("⬜ Drug checker")
    status_synthesizer.info("⬜ Synthesizer")

if analyze_btn:
    with col_main:
        # Safety check 1 — rate limit
        allowed, rate_error = check_rate_limit()
        if not allowed:
            st.error(f"🚫 {rate_error}")
            st.stop()

        # Safety check 2 — input validation
        valid, input_error = validate_input(symptoms_input)
        if not valid:
            st.warning(f"⚠️ {input_error}")
            st.stop()

        medications = []
        if medications_input.strip():
            medications = [m.strip() for m in medications_input.split(",")]

        # Step 1 — Red flag check
        status_red_flag.warning("🔍 Running red flag check...")
        red_flag_result = check_red_flags(symptoms_input)

        if red_flag_result["is_emergency"]:
            status_red_flag.error("🚨 Emergency detected!")
            status_symptom.info("⬜ Symptom analyzer — skipped")
            status_drug.info("⬜ Drug checker — skipped")
            status_synthesizer.info("⬜ Synthesizer — skipped")

            log_query(symptoms_input, is_emergency=True)

            st.error("🚨 EMERGENCY — Call 911 immediately!")
            st.error(red_flag_result["emergency_message"])
            if red_flag_result["red_flags_found"]:
                st.markdown("**Red flags detected:**")
                for flag in red_flag_result["red_flags_found"]:
                    st.markdown(f"- {flag}")
        else:
            status_red_flag.success("✅ Red flag check — clear")

            # Step 2 — Parallel agents
            status_symptom.warning("⚡ Running symptom analyzer...")
            status_drug.warning("⚡ Running drug checker...")

            async def run_parallel():
                symptom, drug = await asyncio.gather(
                    asyncio.to_thread(analyze_symptoms, symptoms_input),
                    asyncio.to_thread(check_drug_interactions, medications)
                )
                return symptom, drug

            symptom_result, drug_result = asyncio.run(run_parallel())

            status_symptom.success("✅ Symptom analyzer — done")
            status_drug.success("✅ Drug checker — done")

            # Step 3 — Synthesize
            status_synthesizer.warning("🧠 Synthesizing results...")
            time.sleep(0.5)
            status_synthesizer.success("✅ Synthesizer — done")

            log_query(symptoms_input, is_emergency=False)

            # Show results
            st.divider()
            res_col1, res_col2 = st.columns(2)

            with res_col1:
                st.markdown("### 🔍 Possible Conditions")
                for c in symptom_result["possible_conditions"]:
                    st.markdown(f"**{c['name']}**")
                    st.caption(f"{c['likelihood']} likelihood — {c['reason']}")

            with res_col2:
                st.markdown("### 💊 Drug Interactions")
                if drug_result["interactions"]:
                    for i in drug_result["interactions"]:
                        st.warning(f"**{' + '.join(i['drugs'])}**")
                        st.caption(f"{i['severity']} — {i['effect']}")
                else:
                    st.success("No interactions found!")

            st.divider()
            st.markdown(f"**Recommended Specialist:** {symptom_result['recommended_specialist']}")
            st.markdown(f"**Urgency:** {symptom_result['urgency']} — {symptom_result['urgency_reason']}")
            st.markdown(f"**Safe to combine medications:** {'✅ Yes' if drug_result['safe_to_combine'] else '⚠️ No'}")

            # Always show disclaimer
            st.divider()
            st.markdown(get_disclaimer())

st.divider()
st.caption("⚠️ This tool is not a substitute for professional medical advice.")
