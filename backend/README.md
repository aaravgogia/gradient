---
title: Heal Backend
emoji: 🩺
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
---

# Heal Backend API

This Hugging Face Docker Space serves the FastAPI backend on port `7860`.

## Deploy

1. Create a new Hugging Face Space and select **Docker** as its SDK.
2. Before pushing the app, add `GROQ_API_KEY`, `GEMINI_API_KEY`, and `HF_API_TOKEN` under the Space's **Settings → Variables and secrets**. The app expects the Groq key during startup.
3. From the project root, clone the Space repository and copy the backend files into it:

   ```cmd
   git clone https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME heal-backend-space
   xcopy /E /I /H /Y backend\* heal-backend-space\
   cd heal-backend-space
   git add .
   git commit -m "Deploy backend Space"
   git push
   ```

   Replace `YOUR_USERNAME` and `YOUR_SPACE_NAME` with the Space repository path shown on Hugging Face.
4. Wait for the Docker build to finish.
5. Open the Space URL and check `/` for the basic health response.

The Space repository root must contain this `README.md`, `Dockerfile`, `requirements.txt`, `main.py`, the JSON assets, and the two `.joblib` model files.

## Run with Docker locally

From the `backend` directory:

```powershell
docker build -t heal-backend .
docker run --rm -p 7860:7860 --env-file ..\.env heal-backend
```

## Secrets

Add these in the Space's **Settings → Variables and secrets**. Do not commit API keys.

- `GROQ_API_KEY` — required for chat, triage, translation, and follow-up routes.
- `GEMINI_API_KEY` — required for document/image analysis.
- `HF_API_TOKEN` — used for Hugging Face embeddings.

The root `/` route is a basic health check. It does not verify that external AI services or diagnosis routes are working.
