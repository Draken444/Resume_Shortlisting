# Resume Shortlister

Streamlit application for AI-assisted resume review. OpenAI creates the final rankings and evaluations. For batches above 35 resumes, the design uses Jev for initial screening before OpenAI evaluates the selected candidates' complete resumes.

## Local setup (Windows PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your OpenAI API key to `.env`, then start the app:

```powershell
streamlit run main.py
```

Scanned PDF and image OCR requires the Tesseract executable to be installed separately from the Python packages.

## Current integration status

- PDF, DOCX, JPG, JPEG and PNG extraction is wired into the Streamlit upload flow.
- OpenAI final evaluation includes a complete-input token estimate and refuses oversized requests without truncating or splitting them.
- Jev integration is pending confirmation of its official endpoint, authentication, request and response schemas, and limits. Batches over 35 currently report this missing integration instead of guessing.
- Evaluation requires an OpenAI key in `.env`.

## GitHub Actions deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for one-time Google Cloud Workload Identity setup and automatic deployment from pushes to main.
