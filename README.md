---
title: Shahzaib Arain AI Portfolio
emoji: 🧠
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# Shahzaib Arain — Data Science & AI Portfolio

Full-stack portfolio powered by a **Python FastAPI backend** that connects directly to [`https://github.com/haa924/shahzaib-portfolio`](https://github.com/haa924/shahzaib-portfolio) and runs AI/ML projects live.

## Features
- Permanent profile photo served from `static/assets/profile.jpg` (browser upload modals removed)
- Automatic GitHub repository syncing (`POST /api/github/sync`, `GET /api/projects`)
- Live Python inference support for:
  - ONNX models (`*.onnx` + optional `labels.json` / `project.json`)
  - Scikit-Learn models (`*.pkl` / `*.joblib`)
  - Custom Python runners (`predict.py` / `inference.py` exposing `predict(data)`)
  - Jupyter Notebooks (`*.ipynb`) & Python apps inspection
- Contact form endpoint (`POST /api/contact`)
- Ready for **Hugging Face Spaces** (`sdk: docker`, port `7860`)

## Run Locally
```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 7860
```
Then open `http://localhost:7860`.

## Private GitHub Repository Note
If `haa924/shahzaib-portfolio` is **Private**, add a `GITHUB_TOKEN` environment variable (locally in `.env`, or in Hugging Face Space **Settings → Variables and secrets**). Otherwise, make the repository **Public** on GitHub and click **Sync GitHub**.

## Deploy to Hugging Face Spaces
1. Create a new Space on Hugging Face with **SDK: Docker**.
2. Push all files (`app.py`, `Dockerfile`, `requirements.txt`, `README.md`, `static/`) to the Space repository.
3. Optional: add `GITHUB_REPO` (defaults to `haa924/shahzaib-portfolio`) and `GITHUB_TOKEN` (if repo is private) under **Settings → Variables and secrets**.
