# Portable Run Instructions

These instructions run the Insider Threat Detection dashboard from a copied
project folder or removable media on another Windows, Linux, or macOS machine.

## Prerequisites

- Python 3.12 or newer
- Python and pip available on `PATH`
- A 64-bit target machine with enough space for NumPy, scikit-learn, XGBoost,
  and SHAP
- Internet access for the first dependency installation, unless the wheels were
  already downloaded separately

The project is portable as source, but its Python dependencies are not bundled
inside the repository. Copying an existing virtual environment between machines
is not recommended.

## Windows Quick Start

1. Copy the entire project folder to the target machine.
2. Open PowerShell in the project root, where `run_app.bat` is located.
3. Run:

```powershell
.\run_app.bat
```

The helper script creates `venv` when needed, installs the project, and starts
the dashboard. Open:

```text
http://127.0.0.1:5000
```

The script uses `venv` for portability. The main project development
instructions use `.venv`; both names are valid but should not be mixed in one
terminal session.

## Manual Windows Setup

```powershell
cd "D:\path\to\Insider Threat Detection"
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
Copy-Item .env.example .env
python app.py
```

## Linux and macOS Setup

```bash
cd "/path/to/Insider Threat Detection"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
cp .env.example .env
python app.py
```

## Required Configuration

Replace the placeholder values in `.env` before use:

```dotenv
FLASK_SECRET_KEY=<long-random-secret>
INSIDER_THREAT_API_KEY=<long-random-api-key>
FLASK_DEBUG=0
SESSION_COOKIE_SECURE=0
THREAT_RESULTS_PATH=
CORS_ORIGINS=
```

Notes:

- `.env` is ignored by Git and must not be copied into public material.
- The dashboard can generate a temporary Flask secret if none is configured,
  but a stable secret is required for persistent or multi-process sessions.
- `INSIDER_THREAT_API_KEY` is required for protected API endpoints.
- Set `SESSION_COOKIE_SECURE=1` only when running behind HTTPS.

## Demo Accounts

Use these accounts only for the in-memory demonstration:

| User | Password | Role |
| --- | --- | --- |
| `aayush` | `aayushadminpass` | Admin |
| `priya` | `analystpass` | User |
| `amit` | `adminpass` | User |
| `aryan` | `aryanpass` | User |

Demo state is held in memory and resets when the process restarts. Do not reuse
these credentials for a real deployment.

## Running the ML Pipeline

The dashboard does not train models automatically. To run the complete training
and reporting pipeline after installing the full project:

```bash
python -m src.main_execution
```

The pipeline uses the project's `data/` files and requires usable threat labels.
Missing labels produce an explicit error rather than random demo labels.

## Portable and Offline Tips

- Prefer a normal file copy rather than running directly from slow removable
  media.
- Never copy `.venv` or `venv` from another operating system.
- Keep `.env`, private datasets, logs, and trained artifacts off public
  removable media unless they have been intentionally sanitized.
- For offline installation, pre-download compatible Python 3.12 wheels with:

```bash
python -m pip download -d wheelhouse ".[dev]"
```

Then install on the target machine with:

```bash
python -m pip install --no-index --find-links wheelhouse -e .
```

## Troubleshooting

If installation fails:

```bash
python --version
python -m pip --version
python -m pip check
```

Confirm that the selected interpreter is Python 3.12 or newer. On Windows, use
`py -3.12` instead of `python` if another Python version is taking precedence.

If the page starts but APIs return `503`, configure
`INSIDER_THREAT_API_KEY` and make sure a results CSV exists in `reports/`, or
set `THREAT_RESULTS_PATH`.

This is a prototype. Do not expose Flask's development server directly to the
internet or use the included demo authentication in production.
