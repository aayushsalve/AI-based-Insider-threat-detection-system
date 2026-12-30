import hmac
import logging
import os
from datetime import datetime
from functools import wraps
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from flask import Flask, jsonify, request

from .config import PATHS
from .security import is_secret_valid, require_secret

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["SECRET_KEY"] = require_secret("FLASK_SECRET_KEY")
API_KEY = require_secret("INSIDER_THREAT_API_KEY")


def load_latest_results():
    configured_path = os.environ.get("THREAT_RESULTS_PATH")
    if configured_path:
        path = Path(configured_path)
        if not path.is_file():
            raise FileNotFoundError(f"Configured results file not found: {path}")
        return pd.read_csv(path)

    candidates = sorted(
        PATHS["reports"].glob("detailed_results_*.csv"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    if not candidates:
        raise FileNotFoundError(
            f"No detailed_results_*.csv found in {PATHS['reports']}"
        )
    return pd.read_csv(candidates[0])


try:
    results_df = load_latest_results()
except FileNotFoundError as exc:
    logger.error("%s", exc)
    results_df = pd.DataFrame()


# API Key validation
def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not is_secret_valid(API_KEY):
            return jsonify({"error": "API authentication is not configured"}), 503
        api_key = request.headers.get("X-API-Key")
        if not api_key or not hmac.compare_digest(api_key, API_KEY):
            return jsonify({"error": "Invalid API key"}), 401
        return f(*args, **kwargs)

    return decorated


# ============ THREAT SCORING ENDPOINTS ============


@app.route("/api/v1/score-user", methods=["POST"])
@require_api_key
def score_user():
    """Score a single user"""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "user_id" not in data:
        return jsonify({"error": "JSON body with user_id is required"}), 400
    user_id = data.get("user_id")

    user_data = results_df[results_df["user_id"] == user_id]
    if user_data.empty:
        return jsonify({"error": "User not found"}), 404

    user = user_data.iloc[0]

    return jsonify(
        {
            "user_id": user_id,
            "risk_score": float(user["risk_score"]),
            "risk_level": user["risk_level"],
            "anomaly_score": float(user["anomaly_score"]),
            "supervised_score": float(user["supervised_score"]),
            "confidence": float(user["confidence"]),
            "timestamp": datetime.now().isoformat(),
        }
    )


@app.route("/api/v1/score-batch", methods=["POST"])
@require_api_key
def score_batch():
    """Score multiple users"""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400
    user_ids = data.get("user_ids", [])
    if not isinstance(user_ids, list) or len(user_ids) > 1000:
        return jsonify({"error": "user_ids must be a list of up to 1000 items"}), 400

    results = []
    for uid in user_ids:
        user_data = results_df[results_df["user_id"] == uid]
        if not user_data.empty:
            user = user_data.iloc[0]
            results.append(
                {
                    "user_id": uid,
                    "risk_score": float(user["risk_score"]),
                    "risk_level": user["risk_level"],
                }
            )

    return jsonify({"results": results, "count": len(results)})


@app.route("/api/v1/threats", methods=["GET"])
@require_api_key
def get_threats():
    """Get all threats above threshold"""
    threshold = request.args.get("threshold", default=5.0, type=float)
    limit = request.args.get("limit", default=50, type=int)

    threats = results_df[results_df["risk_score"] >= threshold].nlargest(
        limit, "risk_score"
    )

    threat_columns = ["user_id", "risk_score", "risk_level", "confidence"]
    return jsonify(
        {"threats": threats[threat_columns].to_dict("records"), "total": len(threats)}
    )


@app.route("/api/v1/critical-threats", methods=["GET"])
@require_api_key
def get_critical_threats():
    """Get only CRITICAL threats"""
    critical = results_df[results_df["risk_level"] == "Critical"]

    threat_data = critical[["user_id", "risk_score", "confidence"]].to_dict("records")

    return jsonify(
        {
            "threats": threat_data,
            "count": len(critical),
            "timestamp": datetime.now().isoformat(),
        }
    )


# ============ USER PROFILE ENDPOINTS ============


@app.route("/api/v1/user/<user_id>/profile", methods=["GET"])
@require_api_key
def user_profile(user_id):
    """Get detailed user profile"""
    user_data = results_df[results_df["user_id"] == user_id]

    if user_data.empty:
        return jsonify({"error": "User not found"}), 404

    user = user_data.iloc[0]

    return jsonify(
        {
            "user_id": user_id,
            "risk_assessment": {
                "risk_score": float(user["risk_score"]),
                "risk_level": user["risk_level"],
                "confidence": float(user["confidence"]),
            },
            "behavior_metrics": {
                "total_activities": int(user["total_activities"]),
                "failed_activities": int(user["failed_activities"]),
                "downloads": int(user["downloads_count"]),
                "sensitive_files": int(user["sensitive_files_accessed"]),
                "after_hours_access": int(user["after_hours_access"]),
                "unique_locations": int(user["unique_locations"]),
            },
            "anomaly_indicators": {
                "anomaly_score": float(user["anomaly_score"]),
                "supervised_score": float(user["supervised_score"]),
                "failed_login_rate": float(user["failed_login_rate"]),
                "sensitive_after_hours_rate": float(user["sensitive_after_hours_rate"]),
            },
        }
    )


# ============ HEALTH & MONITORING ============


@app.route("/api/v1/health", methods=["GET"])
def health():
    """Health check"""
    return jsonify(
        {
            "status": "healthy" if not results_df.empty else "degraded",
            "version": "1.0.0",
            "timestamp": datetime.now().isoformat(),
            "model_status": "not-loaded",
            "data_points": len(results_df),
        }
    )


@app.route("/api/v1/stats", methods=["GET"])
def stats():
    """System statistics"""
    return jsonify(
        {
            "total_users": len(results_df),
            "critical_count": len(results_df[results_df["risk_level"] == "Critical"]),
            "high_count": len(results_df[results_df["risk_level"] == "High"]),
            "avg_risk_score": float(results_df["risk_score"].mean()),
            "avg_confidence": float(results_df["confidence"].mean()),
            "last_updated": datetime.now().isoformat(),
        }
    )


# ============ ERROR HANDLERS ============


@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Bad request"}), 400


@app.errorhandler(401)
def unauthorized(error):
    return jsonify({"error": "Unauthorized"}), 401


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    logger.info("Starting API Server on port 5001")
    app.run(
        debug=os.environ.get("FLASK_DEBUG") == "1",
        host="0.0.0.0",
        port=5001,
    )
