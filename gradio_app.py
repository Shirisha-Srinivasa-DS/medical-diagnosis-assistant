import gradio as gr
from agents.symptom_agent import analyze_symptoms
from agents.drug_agent import check_drug_interactions
from agents.red_flag_agent import check_red_flags
import asyncio
import os

def run_diagnosis(symptoms, medications_str):
    if not symptoms or len(symptoms.strip()) < 10:
        return "⚠️ Please describe your symptoms in more detail.", "", "", ""

    medications = []
    if medications_str.strip():
        medications = [m.strip() for m in medications_str.split(",")]

    # Step 1 — Red flag check
    red_flag = check_red_flags(symptoms)

    if red_flag["is_emergency"]:
        emergency_msg = f"🚨 EMERGENCY\n\n{red_flag['emergency_message']}\n\nRed flags:\n"
        for flag in red_flag["red_flags_found"]:
            emergency_msg += f"• {flag}\n"
        return emergency_msg, "⚠️ Skipped", "⚠️ Skipped", "🚨 Emergency detected"

    # Step 2 — Parallel agents
    async def run_parallel():
        symptom, drug = await asyncio.gather(
            asyncio.to_thread(analyze_symptoms, symptoms),
            asyncio.to_thread(check_drug_interactions, medications)
        )
        return symptom, drug

    symptom_result, drug_result = asyncio.run(run_parallel())

    # Format conditions
    conditions_text = ""
    for c in symptom_result["possible_conditions"]:
        conditions_text += f"**{c['name']}** — {c['likelihood']} likelihood\n{c['reason']}\n\n"

    # Format drug interactions
    drug_text = ""
    if drug_result["interactions"]:
        for i in drug_result["interactions"]:
            drug_text += f"⚠️ {' + '.join(i['drugs'])} — {i['severity']}\n{i['effect']}\n\n"
    else:
        drug_text = "✅ No interactions found!"

    # Format summary
    summary = f"""
**Recommended Specialist:** {symptom_result['recommended_specialist']}
**Urgency:** {symptom_result['urgency']} — {symptom_result['urgency_reason']}
**Safe to combine medications:** {'✅ Yes' if drug_result['safe_to_combine'] else '⚠️ No'}

⚠️ This tool is for educational purposes only. Always consult a qualified healthcare professional.
"""

    return conditions_text, drug_text, summary, "✅ All agents completed"

# Build Gradio UI
with gr.Blocks(title="Medical Diagnosis Assistant") as demo:
    gr.Markdown("# 🏥 Medical Diagnosis Assistant")
    gr.Markdown("Powered by Claude AI · For educational purposes only")

    with gr.Row():
        with gr.Column():
            symptoms_input = gr.Textbox(
                label="Describe your symptoms",
                placeholder="e.g. headache, fever, and fatigue for the past 2 days",
                lines=4
            )
            medications_input = gr.Textbox(
                label="Current medications (comma separated)",
                placeholder="e.g. aspirin, warfarin, ibuprofen"
            )
            analyze_btn = gr.Button("Analyze", variant="primary")

        with gr.Column():
            status_output = gr.Textbox(label="Pipeline Status", interactive=False)

    with gr.Row():
        conditions_output = gr.Markdown(label="Possible Conditions")
        drug_output = gr.Markdown(label="Drug Interactions")

    summary_output = gr.Markdown(label="Summary")

    analyze_btn.click(
        fn=run_diagnosis,
        inputs=[symptoms_input, medications_input],
        outputs=[conditions_output, drug_output, summary_output, status_output]
    )

if __name__ == "__main__":
    demo.launch()
