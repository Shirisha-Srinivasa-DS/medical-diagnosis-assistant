import gradio as gr
import asyncio
import os
import traceback

# Force read API key from environment before importing agents
api_key = os.environ.get("ANTHROPIC_API_KEY")
os.environ["ANTHROPIC_API_KEY"] = api_key or ""

from agents.symptom_agent import analyze_symptoms
from agents.drug_agent import check_drug_interactions
from agents.red_flag_agent import check_red_flags

def run_diagnosis(symptoms, medications_str):
    try:
        if not symptoms or len(symptoms.strip()) < 10:
            return "Please describe your symptoms in more detail.", "", ""

        medications = []
        if medications_str and medications_str.strip():
            medications = [m.strip() for m in medications_str.split(",")]

        red_flag = check_red_flags(symptoms)

        if red_flag["is_emergency"]:
            emergency_msg = "🚨 EMERGENCY — Call 911 immediately!\n\n"
            emergency_msg += red_flag["emergency_message"] + "\n\n"
            for flag in red_flag["red_flags_found"]:
                emergency_msg += f"• {flag}\n"
            return emergency_msg, "⚠️ Skipped", "⚠️ Skipped"

        async def run_parallel():
            symptom, drug = await asyncio.gather(
                asyncio.to_thread(analyze_symptoms, symptoms),
                asyncio.to_thread(check_drug_interactions, medications)
            )
            return symptom, drug

        symptom_result, drug_result = asyncio.run(run_parallel())

        conditions_text = "## Possible Conditions\n\n"
        for c in symptom_result["possible_conditions"]:
            conditions_text += f"**{c['name']}** — {c['likelihood']} likelihood\n"
            conditions_text += f"{c['reason']}\n\n"
        conditions_text += f"**Recommended Specialist:** {symptom_result['recommended_specialist']}\n\n"
        conditions_text += f"**Urgency:** {symptom_result['urgency']} — {symptom_result['urgency_reason']}"

        drug_text = "## Drug Interactions\n\n"
        if drug_result["interactions"]:
            for i in drug_result["interactions"]:
                drug_text += f"⚠️ **{' + '.join(i['drugs'])}** — {i['severity']}\n"
                drug_text += f"{i['effect']}\n\n"
            drug_text += f"**Safe to combine:** {'✅ Yes' if drug_result['safe_to_combine'] else '⚠️ No'}"
        else:
            drug_text += "✅ No interactions found!"

        disclaimer = "⚠️ This tool is for educational purposes only. Always consult a qualified healthcare professional. In case of emergency, call 911."

        return conditions_text, drug_text, disclaimer

    except Exception as e:
        error_details = traceback.format_exc()
        return f"❌ Error: {str(e)}\n\n```\n{error_details}\n```", "", ""

demo = gr.Interface(
    fn=run_diagnosis,
    inputs=[
        gr.Textbox(
            label="Describe your symptoms",
            placeholder="e.g. headache, fever, and fatigue for the past 2 days",
            lines=4
        ),
        gr.Textbox(
            label="Current medications (comma separated)",
            placeholder="e.g. aspirin, warfarin, ibuprofen",
            lines=2
        )
    ],
    outputs=[
        gr.Markdown(label="Conditions & Urgency"),
        gr.Markdown(label="Drug Interactions"),
        gr.Markdown(label="Disclaimer")
    ],
    title="🏥 Medical Diagnosis Assistant",
    description="Powered by Claude AI · For educational purposes only",
    flagging_mode="never"
)

demo.launch(server_name="0.0.0.0", server_port=7860)
