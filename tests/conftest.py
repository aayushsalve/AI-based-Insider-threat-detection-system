import os

os.environ.setdefault(
    "FLASK_SECRET_KEY",
    "test-flask-secret-" + ("a" * 32),
)
os.environ.setdefault(
    "INSIDER_THREAT_API_KEY",
    "test-api-secret-" + ("b" * 32),
)
