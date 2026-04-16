---
title: career_conversation
app_file: app.py
sdk: gradio
sdk_version: 6.5.1
---

# Career Conversation

An AI-powered interactive resume chatbot. Visitors can have a natural conversation to explore Varun's career background, skills, and experience — the bot answers in first person, captures interested leads via email, and logs any questions it couldn't answer via Pushover notifications.

## How it works

- Built with Gradio for the chat UI
- Uses GPT-4o-mini to power the conversation
- Loads context from `me/resume.pdf` and `me/summary.txt` at startup
- Two tools available to the model:
  - `record_user_details` — saves a visitor's name/email when they express interest
  - `record_unknown_question` — logs any question the bot couldn't answer
- Both tools fire Pushover push notifications in real time

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file:
```
OPENAI_API_KEY=sk-...
PUSHOVER_TOKEN=...
PUSHOVER_USER=...
```

Place your resume as `me/resume.pdf` and a short bio as `me/summary.txt`.

## Run

```bash
python app.py
```

Opens a Gradio interface at `http://localhost:7860`.

## Files

| File | Purpose |
|------|---------|
| `app.py` | Main app — chat logic, tool definitions, Gradio UI |
| `me/resume.pdf` | Resume loaded as context for the bot |
| `me/summary.txt` | Short personal summary loaded as context |
| `requirements.txt` | Python dependencies |
