# Lecture Voice-to-Notes Generator

This project is a modular Streamlit app that converts lecture audio into summarized notes, quizzes, and flashcards using Whisper for speech-to-text and Google Gemini API for generative AI.

## Project Structure

- Active (modular) files at project root:
   - `app.py` — Main Streamlit app (imports modular helpers)
   - `auth.py` — Authentication UI helpers (demo)
   - `transcription.py` — Audio download and transcription helpers
   - `content_generation.py` — Notes generation (local fallback + optional Gemini hook)
   - `supabase_client.py` — Storage abstraction (Supabase or local JSON fallback)
   - `requirements.txt`, `Dockerfile`, `k8s/`, and helper scripts

- Archived (kept under `archive/`): older `core/` and `backend/` modules that were consolidated into the top-level modular files. These were preserved for reference and moved to `archive/` to avoid import conflicts.

## Setup

1. Create and activate virtual environment, then install dependencies:

   ```bash
   venv_setup.bat
   ```

2. Set environment variables in `.env` file:
   - SUPABASE_URL
   - SUPABASE_ANON_KEY
   - GOOGLE_API_KEY

3. Create the 'notes' table in Supabase dashboard with the following columns:
   - id (uuid, primary key, default gen_random_uuid())
   - user_id (text)
   - transcript (text)
   - notes (text)
   - created_at (timestamptz, default now())

4. Run the app locally:

   ```bash
   streamlit run app.py
   ```

### Setup (Windows)

1. Open Command Prompt in the project root.
2. Run: `venv_setup.bat`
3. Activate venv: `venv\Scripts\activate.bat`
4. (Optional) Install additional packages listed in `requirements.txt`

## Run

- Basic runtime check:

  ```bash
  python main.py --run
  ```

- Show version:

  ```bash
  python main.py --version
  ```

This repository now contains a minimal runnable entry point (`main.py`) that does not require third-party packages. Replace or extend `main.py` with your project's logic and add imports to `requirements.txt` as needed.

## Docker

Build the Docker image:

```bash
docker build -t lecture-voice-notes-app .
```

Run the Docker container:

```bash
docker run -p 8501:8501 --env-file .env lecture-voice-notes-app
```

## Kubernetes

Apply Kubernetes manifests:

```bash
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

## Notes

- Ensure your API keys and Supabase credentials are base64 encoded in `k8s/secrets.yaml`.
- Modify replicas in `k8s/deployment.yaml` as needed.

# Lecture Voice to Notes Generator (lightweight mode)

This repository has been adjusted to avoid importing heavy ML libraries at module import time.
By default it uses lightweight utilities and a fallback so Streamlit apps can start without
transformers/torch/tensorflow.

Quick setup (Windows):
1. Create and activate a venv (see venv_setup.bat).
2. Install minimal dependencies:
   pip install -r requirements.txt

Lightweight transcription:
- If you install SpeechRecognition, the app will attempt to transcribe audio using the Google Web Speech API (no heavy local model required).
  pip install SpeechRecognition
- To support more audio formats, install pydub and ensure ffmpeg is available on PATH.

Optional heavy local models:
- If you want to run local Transformer/Whisper models, install the heavy dependencies manually:
  pip install transformers torch
  or for TF: pip install transformers tensorflow tf-keras
Be aware these are large and may trigger Keras 3 compatibility issues unless you install tf-keras.

Runtime behavior:
- The app now avoids heavy imports at startup and will show friendly messages in Streamlit if transcription is unavailable.
- Replace or extend transcription.py if you have a preferred backend.

# Lecture Voice to Notes Generator (minimal skeleton)

Quick setup (Windows):
1. Open Command Prompt in project root.
2. Run: venv_setup.bat
3. Activate venv: venv\Scripts\activate.bat

Install optional dependencies:
- Edit requirements.txt if needed, then: pip install -r requirements.txt

Run basic check:
- python main.py --run
- python main.py --version

Next steps:
- Replace run_placeholder() in main.py with your audio capture, transcription, and note-generation logic.
- Add API keys to a .env file (listed in .gitignore) and load them using python-dotenv if needed.

# Lecture Voice to Notes Generator — lightweight local demo

Quick start:
1. Create a venv and install dependencies:
   python -m venv venv
   venv\Scripts\activate.bat
   pip install -r requirements.txt

2. (Optional) For audio transcription, install:
   pip install SpeechRecognition
   To support mp3/m4a you may need ffmpeg and optionally pydub:
   pip install pydub

3. Run the app:
   streamlit run app.py

Behavior:
- The app will use SpeechRecognition (Google Web API) for transcription if installed.
- If SpeechRecognition isn't installed or transcription fails, paste the transcript manually into the textbox.
- Notes are generated locally (no heavy ML, no external APIs) and can be saved to a local JSON file.

This demo intentionally avoids heavy ML libraries so it runs on lightweight environments.

# Lecture Voice-to-Notes Generator — modular layout

Quick start (local, Python):
1. Create venv, activate, install deps:
   python -m venv venv
   venv\Scripts\activate.bat  (Windows) or source venv/bin/activate (mac/linux)
   pip install -r requirements.txt

2. Run Streamlit frontend:
   streamlit run app.py

Optional backend (FastAPI):
1. Run backend:
   uvicorn backend.api:app --reload

2. In the frontend Options, check "Call API..." and set API URL to http://localhost:8000

Docker (recommended for consistent testing):
1. Build & run both services:
   docker-compose up --build

2. Open frontend: http://localhost:8501

Notes:
- Whisper/Gemini/Supabase are optional. Enable by setting environment variables and installing respective clients.
- For Whisper local use: install whisper + torch and set TRANSCRIBER_BACKEND=whisper and WHISPER_MODEL as desired.
- For Gemini/use of external LLM: implement a secure wrapper and set GEMINI_ENABLED=1 (this repo includes a placeholder, not a direct implementation).
