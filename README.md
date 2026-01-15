# Terminator CleanerBott API Wrapper

This project wraps the existing image cleaning pipeline (`regenerator.py`) with a lightweight Flask API so virtual assistants can upload images and download the cleaned results as a ZIP archive. The core cleaning logic remains unchanged and runs in an isolated temporary workspace per request.

## Prerequisites

- Python 3.9+
- ExifTool installed at the path configured in `regenerator.py`
- (Optional) A Python virtual environment

## Installation

1. (Optional) Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Configuration

Set the API key that incoming requests must provide via the `x-api-key` header.

- macOS/Linux:
  ```bash
  export CLEANER_API_KEY="your-secret-key"
  ```
- Windows (Command Prompt):
  ```cmd
  set CLEANER_API_KEY=your-secret-key
  ```
- Windows (PowerShell):
  ```powershell
  $env:CLEANER_API_KEY="your-secret-key"
  ```

## Run the API Locally

Start the Flask server (development mode):

```bash
python app.py
```

The server listens on `http://localhost:5000`.

## Test the Cleaner API

Prepare four sample images (`img1.jpg` … `img4.jpg`) in your current directory, then execute:

- macOS/Linux:
  ```bash
  curl -X POST "http://localhost:5000/api/clean" \
    -H "x-api-key: your-secret-key" \
    -F "files=@img1.jpg" \
    -F "files=@img2.jpg" \
    -F "files=@img3.jpg" \
    -F "files=@img4.jpg" \
    -o cleaned.zip
  ```
- Windows PowerShell:
  ```powershell
  curl -Method Post "http://localhost:5000/api/clean" \
    -Headers @{"x-api-key"="your-secret-key"} \
    -Form @{files=Get-Item .\img1.jpg; files=Get-Item .\img2.jpg; files=Get-Item .\img3.jpg; files=Get-Item .\img4.jpg} \
    -OutFile cleaned.zip
  ```

The response `cleaned.zip` contains the regenerated images produced in the per-request temporary output folder.

## Deployment on Railway

1. Commit this repository to a Git provider (GitHub, GitLab, etc.).
2. Create a new Railway project and select **Deploy from GitHub Repo**.
3. When prompted for the build environment, choose Python and ensure `requirements.txt` is detected.
4. Set the service environment variable:
   - `CLEANER_API_KEY` → `your-production-secret`
5. Railway automatically detects the `Procfile` and runs `gunicorn app:app --bind 0.0.0.0:$PORT`.
6. After deployment, note the generated domain. Your API endpoints will be:
   - `https://<your-railway-domain>/health`
   - `https://<your-railway-domain>/api/clean`

The API never writes to the repository’s persistent `input/` or `output/` directories—each request uses temporary folders that are removed once processing completes.
