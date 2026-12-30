# INSIDER THREAT DETECTION SYSTEM - SOC USER GUIDE

This guide describes how to operate the current dashboard and demo workflow in
this repository.

## Scope

The current system is a project prototype with:

- a Flask-based dashboard
- local demo authentication
- synthetic or demo-oriented activity generation
- 0-10 risk scoring
- admin actions for response simulation

It is not integrated with enterprise SSO, live SIEM ingestion, or an externally
secured API gateway.

## Accessing the Dashboard

Start the app from the project root:

```powershell
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

## Demo Accounts

The primary demo accounts defined in the application are:

- Admin: `aayush` / `aayushadminpass`
- User: `amit` / `adminpass`
- User: `priya` / `analystpass`

Additional demo users are generated at runtime. Their account states and
actions reset when the application restarts.

## Current Risk Model

The current dashboard computes risk from four weighted factors:

- Anomaly: 40%
- Sensitive access: 30%
- Login anomaly: 20%
- Behavioral signal: 10%

Risk is shown on a 0-10 scale.

## Risk Levels

The Flask dashboard uses these thresholds:

| Level | Score range | Suggested response |
| --- | --- | --- |
| Critical | 7.5 to 10.0 | Immediate review and escalation |
| High | 5.0 to 7.4 | Prompt review |
| Medium | 2.5 to 4.9 | Monitor and review trends |
| Low | 0.0 to 2.4 | Routine observation |

## Dashboard Sections

### Summary Cards

The cards show:

- total users
- critical threats
- high-risk users
- flagged activity counts

### Risk Distribution

The distribution chart summarizes the user population by risk level.

### Top-Risk Users

The leaderboard surfaces users with the highest scores for quick triage.

### Recent User Activities

This table lists recent flagged and normal actions, ordered by risk score.

### User Management

An admin account can:

- restrict a user
- block a user
- unblock a user
- change a user's demo role

These controls simulate response actions for demonstration; they do not modify
an external identity provider or enterprise endpoint system.

## Dashboard API Endpoints

The dashboard application exposes:

### Risk Data

```text
GET /api/v1/risk
```

Returns risk scores, levels, factor breakdowns, and user statuses.

### Threat Summary

```text
GET /api/v1/threats
```

Returns simplified trend and distribution data for the demo dashboard.

The separate ML API in `src/api.py` has API-key enforcement. Configure
`INSIDER_THREAT_API_KEY` in `.env` and send it as `X-API-Key`. Never document or
commit a real key.

## Suggested Analyst Workflow

1. Log in to the dashboard.
2. Review Critical and High users first.
3. Inspect recent activity for the highest-scoring entries.
4. Open a user profile for a narrower review.
5. Validate whether unusual behavior has a legitimate explanation.
6. As an admin, use Restrict or Block only to demonstrate a response.
7. Use generated files in `reports/` as supporting evaluation evidence.

## Important Limitations

- The dashboard uses demo users and generated activity, not live telemetry.
- Some scripts are experimental or legacy and are not the main execution path.
- Stored risk values and demo actions are in memory and reset on restart.
- Reference evaluation metrics must be reproduced after data or model changes.
- Pickle and joblib artifacts must only be loaded from trusted sources.
- Flask's development server is not suitable for internet-facing deployment.

## Troubleshooting

### Dashboard does not load

- Confirm the application started without an exception.
- Confirm port `5000` is available.
- Run `python -m pip check`.
- Confirm the active interpreter is Python 3.12 or newer.

### Login fails

- Confirm the username and password match a demo account above.
- Check for accidental spaces.
- Restart the application if an earlier demo action changed session state.

### Risk values change after a user action

This is expected. The application recalculates risk when statuses such as
`Restricted`, `Blocked`, or `Active` change.

### API returns `503`

For the protected ML API, configure `INSIDER_THREAT_API_KEY` and make sure a
`detailed_results_*.csv` report exists, or set `THREAT_RESULTS_PATH`.

## Support

Include the operating system, Python version, command, and non-sensitive error
text in a GitHub issue. Do not include credentials, `.env` contents, API keys,
private activity records, or organizational data.

Repository: https://github.com/aayushsalve/AI-based-Insider-threat-detection-system
