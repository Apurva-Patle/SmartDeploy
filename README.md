# SmartDeploy: Deployment Failure Detector

SmartDeploy is a beginner-friendly DevOps portfolio project. It demonstrates a Python web application, automated tests, Docker packaging, GitHub Actions CI, controlled failure simulation, and troubleshooting guidance.

## What it does

- Exposes a `/health` endpoint for a basic health check.
- Simulates common deployment/application failures without damaging the computer.
- Records recent demo errors in memory.
- Provides a rule-based explanation at `/diagnose`.
- Offers an optional LLM-assisted explanation at `/ai-diagnose` when configured.
- Runs automated tests and builds a Docker image through GitHub Actions.

> This is a learning demo, not a production monitoring platform. The in-memory error list resets when the application restarts. The AI endpoint is optional and should only receive synthetic, non-sensitive demo logs.

## System Architecture & Workflow

```mermaid
flowchart TD
    Dev[Developer Pushes Code to GitHub] --> CI[GitHub Actions CI Pipeline]
    
    subgraph CI_Pipeline [Automated CI/CD Verification]
        CI --> Tests[Run Unit Tests: unittest]
        Tests --> Build[Build Docker Image: smartdeploy:1.0]
    end

    Build --> Container[Run Flask App in Container :5000]

    subgraph Runtime [Failure Detection & Diagnosis Flow]
        Container --> Health[GET /health: Status Check]
        Container --> Sim[GET /simulate-failure: missing_env / database_timeout / port]
        Sim --> Log[(In-Memory Error Log: Last 20)]
        Log --> Rule[GET /diagnose: Rule-Based Root Cause]
        Log -.->|Optional API Key| AI[GET /ai-diagnose: LLM Troubleshooting]
    end
```


## Project structure

```text
SmartDeploy/
├── .github/
│   └── workflows/
│       └── ci.yml
├── tests/
│   └── test_app.py
├── app.py
├── ai_assistant.py
├── requirements.txt
├── requirements-ai.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.11 or newer (the Docker image uses Python 3.12)
- Git
- Docker Desktop (for container steps)
- A GitHub account

## Run locally on Windows PowerShell

Open PowerShell in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m unittest discover -s tests -v
python app.py
```

If PowerShell blocks activation, use this for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Open these URLs in your browser:

- `http://127.0.0.1:5000/`
- `http://127.0.0.1:5000/health`
- `http://127.0.0.1:5000/simulate-failure?type=missing_env`
- `http://127.0.0.1:5000/simulate-failure?type=database_timeout`
- `http://127.0.0.1:5000/simulate-failure?type=port`
- `http://127.0.0.1:5000/diagnose`

The simulated-failure endpoints intentionally return HTTP 500 or 503. That is expected for this demonstration.

## Run with Docker

Make sure Docker Desktop is running. In PowerShell, from the project folder:

```powershell
docker build -t smartdeploy:1.0 .
docker run --name smartdeploy-demo -p 5000:5000 smartdeploy:1.0
```

Visit `http://127.0.0.1:5000/health`. In another PowerShell window:

```powershell
docker logs smartdeploy-demo
docker stop smartdeploy-demo
docker rm smartdeploy-demo
```

If port 5000 is already in use, use `-p 8080:5000` and visit `http://127.0.0.1:8080/health`.

## Optional AI setup

The basic project works without an AI API key. The rule-based `/diagnose` endpoint is not generative AI.

To enable `/ai-diagnose`, first review the provider's pricing, data handling and usage limits. API access may cost money; do not assume it is free. Never put the key in source code or GitHub.

```powershell
pip install -r requirements-ai.txt
$env:OPENAI_API_KEY="your-key-for-this-terminal-only"
# Optional:
$env:OPENAI_MODEL="gpt-4.1-mini"
python app.py
```

Simulate an error, then visit `http://127.0.0.1:5000/ai-diagnose`. Remove the environment variable after testing:

```powershell
Remove-Item Env:OPENAI_API_KEY
```

Use only synthetic sample logs. The AI can be wrong; treat its output as a suggestion, not proof or an automatic fix.

## GitHub setup

Create an empty public repository named `SmartDeploy` on GitHub. Do not add a README on GitHub if you already have this local README.

Then run in PowerShell from this folder:

```powershell
git init
git add .
git commit -m "Build SmartDeploy starter application"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/SmartDeploy.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. GitHub Actions should start automatically. Open the repository's **Actions** tab and check that the workflow passes.

For later updates:

```powershell
git add .
git commit -m "Describe your change"
git push
```

## How to demonstrate a failure

1. Start the application.
2. Visit `/simulate-failure?type=missing_env`.
3. Notice that the request returns HTTP 500 and the error is recorded.
4. Visit `/diagnose` to read the rule-based explanation.
5. Try `database_timeout` and `port` to compare explanations.
6. Run the automated tests and show the successful GitHub Actions workflow.

## Current limitations and future improvements

- Demo errors are held in memory and disappear on restart.
- The failure types are intentionally simulated; the app does not actually connect to a database.
- The AI assistant only sees the supplied error message; it does not inspect AWS or Docker automatically.
- Future improvements: deploy to a secured cloud host, add persistent logs, add Prometheus/Grafana monitoring, and use least-privilege cloud permissions.

## Interview summary

"SmartDeploy is a learning project that demonstrates CI automation and basic deployment troubleshooting. GitHub Actions runs unit tests and builds the Docker image whenever I push code. The app includes controlled failure scenarios and an endpoint that suggests likely causes from the recorded error. I also added an optional LLM integration to summarize an error and suggest safe investigation steps. The AI is advisory only; it does not make automatic production changes."
