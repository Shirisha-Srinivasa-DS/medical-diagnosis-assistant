# 🏥 Medical Diagnosis Assistant

A production-ready multi-agent AI system for medical symptom analysis built with Claude AI.

Live Demo: https://huggingface.co/spaces/shirisha2002/medical-diagnosis-assistant

## What it does

A user describes their symptoms and medications. Three specialist AI agents analyze the input simultaneously and return a structured diagnosis report with possible conditions, drug interactions, and urgency level.

## Key Features

- Multi-agent parallel execution — 3x faster than sequential
- Safety-first pipeline — emergencies stop the pipeline immediately
- Real-time agent visualization in UI
- Input validation and rate limiting
- 86.7% accuracy on 15-case evaluation suite

## Tech Stack

- LLM: Claude API (claude-sonnet-4-6)
- Agents: Python + asyncio
- UI: Gradio
- Deployment: Hugging Face Spaces

## Evaluation Results

- Symptom Analyzer: 5/5 — 100%
- Red Flag Detector: 5/5 — 100%
- Drug Interaction: 3/5 — 60%
- Overall: 13/15 — 86.7%

## Run Locally

git clone https://github.com/shirisha2002/medical-diagnosis-assistant
cd medical-diagnosis-assistant
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "ANTHROPIC_API_KEY=your_key_here" > .env
streamlit run app.py

## Disclaimer

This tool is for educational purposes only and does not constitute medical advice.
Always consult a qualified healthcare professional for diagnosis and treatment.
In case of emergency, call 911 immediately.

## Author

Built by Shirisha as a portfolio project to demonstrate multi-agent LLM systems.