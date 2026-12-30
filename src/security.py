import os

PLACEHOLDER_SECRETS = {
    "replace-with-a-long-random-value",
    "change-me",
    "changeme",
}


def require_secret(name: str, min_length: int = 32) -> str:
    value = os.environ.get(name, "").strip()
    if not is_secret_valid(value, min_length):
        raise RuntimeError(
            f"{name} must be configured with a non-placeholder value of at "
            f"least {min_length} characters"
        )
    return value


def is_secret_valid(value: str | None, min_length: int = 32) -> bool:
    if value is None:
        return False
    normalized = value.strip()
    return (
        len(normalized) >= min_length and normalized.lower() not in PLACEHOLDER_SECRETS
    )
