# INSIDER THREAT DETECTION SYSTEM

An academic, deployment-oriented prototype for detecting insider threats with
hybrid anomaly detection, supervised probability estimation, weighted risk
scoring, automated reporting, and a Flask-based SOC dashboard.

## Project Status

The repository currently includes:

- IsolationForest and One-Class SVM anomaly detection
- configurable supervised classification with probability calibration
- XGBoost as the configured supervised model, with RandomForest and
  HistGradientBoosting alternatives in the training code
- weighted risk scoring on a 0-10 scale
- generated model, threshold, and reporting artifacts
- a Flask dashboard for demo monitoring and response simulation
- pytest coverage, Ruff checks, and installable Python packaging

This is a working prototype for academic demonstration and evaluation. It is
not yet a production security product: the dashboard uses in-memory demo users,
model and report artifacts are file-based, and no database or production WSGI
deployment is included.

## Reference Evaluation Results

The existing five-fold cross-validation report records:

| Metric | Average | Standard deviation |
| --- | ---: | ---: |
| Precision | 88.0% | 12.2% |
| Recall | 78.2% | 16.0% |
| F1-score | 82.0% | 11.8% |
| Accuracy | 92.0% | 3.0% |

Source: `reports/model_performance_20260217_124358.csv`, generated on
February 17, 2026. These are reference results from the existing artifacts and
should be reproduced whenever data, features, labels, or model configuration
changes.

## Detection Pipeline

```text
Activity, file-access, login, and user data
                    |
                    v
        Per-user feature engineering
                    |
          +---------+----------+
          |                    |
          v                    v
  Unsupervised scoring   Supervised scoring
  IsolationForest 60%     Configurable classifier
  One-Class SVM 40%       + probability calibration
          |                    |
          +---------+----------+
                    v
      Behavioral and access risk factors
                    |
                    v
          0-10 risk score and level
                    |
                    v
     Dashboard, API output, and reports
```

The primary training workflow is implemented in `src/main_execution.py`.
Configuration for models, risk weights, thresholds, and paths is maintained in
`src/config.py`.

## Core Capabilities

- User-level feature aggregation from activity, sensitive-access, and login data
- IsolationForest and One-Class SVM anomaly scoring
- Supervised XGBoost scoring with calibrated probabilities
- SMOTE or oversampling support for imbalanced training labels
- Threshold analysis and five-fold cross-validation reports
- Composite risk scores and configurable risk levels
- Explainability using SHAP when available, with a feature-importance fallback
- Flask dashboard, JSON API, authentication, and role-based demo actions
- Data and model drift utilities

## Project Layout

```text
Insider Threat Detection/
|-- Data/                  # Raw/processed data and trained model artifacts
|-- Notebook/              # Exploratory notebook
|-- docs/                  # Project report and presentation material
|-- reports/               # Generated evaluation and threat reports
|-- src/                   # Application, API, ML, and reporting code
|-- tests/                 # pytest regression tests
|-- app.py                 # Dashboard entry point
|-- pyproject.toml         # Package and tool configuration
|-- requirements.txt       # Runtime installation
`-- requirements-dev.txt   # Development installation
```

## Requirements

- Python 3.12 or newer
- pip
- A 64-bit environment capable of installing NumPy, scikit-learn, XGBoost, and
  SHAP

## Installation

Clone the repository and enter the project directory:

```bash
git clone https://github.com/aayushsalve/AI-based-Insider-threat-detection-system.git
cd "Insider Threat Detection"
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project:

```bash
python -m pip install -e .
```

For development and testing:

```bash
python -m pip install -e ".[dev]"
```

## Configuration

Copy the environment template:

```powershell
Copy-Item .env.example .env
```

Replace the placeholder values in `.env`:

```dotenv
FLASK_SECRET_KEY=<long-random-secret>
INSIDER_THREAT_API_KEY=<long-random-api-key>
FLASK_DEBUG=0
SESSION_COOKIE_SECURE=0
THREAT_RESULTS_PATH=
CORS_ORIGINS=
```

Important configuration rules:

- `.env` is ignored by Git and must not be committed.
- Set `SESSION_COOKIE_SECURE=1` when serving the app over HTTPS.
- `THREAT_RESULTS_PATH` may point to a specific report CSV. If empty, the API
  uses the newest `detailed_results_*.csv` file in `reports/`.
- `CORS_ORIGINS` is a comma-separated allowlist. CORS remains disabled when the
  value is empty.

The ML pipeline settings are located in `src/config.py`.

## Running the Project

### Dashboard

```bash
python app.py
```

The default local URL is `http://127.0.0.1:5000`.

### Main ML Pipeline

```bash
python -m src.main_execution
```

This command loads and processes data, aligns labels by user ID, trains the
configured models, evaluates predictions, calculates risk, and generates
reports. Missing labels cause the pipeline to fail explicitly rather than
generating random labels.

### API

```bash
python -m src.api
```

Protected API endpoints require:

```http
X-API-Key: <INSIDER_THREAT_API_KEY>
```

The API includes health, statistics, batch/single scoring, threat-listing, and
critical-threat routes. The health endpoint reports a degraded state when no
results artifact is available.

## Testing and Quality Checks

Run all regression tests:

```bash
pytest
```

Run lint checks:

```bash
ruff check .
```

Compile-check Python files:

```bash
python -m compileall -q app.py src tests
```

The included tests cover authentication, role restrictions, deterministic risk
scoring, API-key enforcement, API validation, and per-user feature extraction.

## Performance and Operational Notes

- Model performance depends on the quality and representativeness of labels.
- Cross-validation results should not be treated as a guarantee for unseen
  organizational data.
- Trained pickle/joblib artifacts must only be loaded from trusted sources.
- Generated models and reports should be versioned before deployment.
- Monitor data drift, calibration, false positives, and recall after each
  retraining cycle.
- Do not expose Flask's development server directly to the internet. Use a
  production WSGI server, HTTPS, persistent storage, centralized secrets, and
  request rate limiting for a real deployment.

## Documentation

- [HYBRID_MODEL_ARCHITECTURE.md](HYBRID_MODEL_ARCHITECTURE.md) â€” model overview
- [src](src) â€” application and ML implementation
- [Notebook/exploration.ipynb](Notebook/exploration.ipynb) â€” data exploration
- [reports](reports) â€” generated evaluation and analysis artifacts

## Contributing

1. Create a feature branch.
2. Install development dependencies.
3. Add or update focused tests.
4. Run `pytest` and `ruff check .`.
5. Open a pull request with the behavior change and relevant evidence.

Do not commit `.env`, generated secrets, personal data, local virtual
environments, logs, or unreviewed model artifacts.

## License

This project is intended to be distributed under the MIT License. Ensure the
repository contains the corresponding `LICENSE` file before public release.

## Support

For bugs, feature requests, setup problems, and usage questions, open an issue
in the project repository and include:

- operating system and Python version
- exact command and complete error text
- package versions from `python -m pip freeze`
- non-sensitive steps that reproduce the problem
- whether the issue occurs with the checked-in data or a custom dataset

Do not include API keys, `.env` contents, credentials, private activity data, or
sensitive organizational information in support requests.

Project repository:
[aayushsalve/AI-based-Insider-threat-detection-system](https://github.com/aayushsalve/AI-based-Insider-threat-detection-system)

## Author

**Aayush Salve** â€” [GitHub](https://github.com/aayushsalve)

**Status:** Active development
**Documentation updated:** December 30, 2026
