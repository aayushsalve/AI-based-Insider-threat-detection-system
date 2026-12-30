import secrets
from pathlib import Path


def create_env_file(project_root: Path) -> Path:
    env_path = project_root / ".env"
    if env_path.exists():
        return env_path

    env_path.write_text(
        "\n".join(
            [
                f"FLASK_SECRET_KEY={secrets.token_hex(32)}",
                f"INSIDER_THREAT_API_KEY={secrets.token_hex(32)}",
                "FLASK_DEBUG=0",
                "SESSION_COOKIE_SECURE=0",
                "THREAT_RESULTS_PATH=",
                "CORS_ORIGINS=",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return env_path


if __name__ == "__main__":
    path = create_env_file(Path(__file__).resolve().parent.parent)
    print(f"Environment file ready: {path}")
