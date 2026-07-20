from pathlib import Path
from typing import Any


DEFAULT_POLICY = {
    "required_tags": ["owner", "cost_center", "environment"],
    "allowed_environments": ["dev", "test", "prod"],
    "max_idle_days": 14,
    "budget_warning_percent": 80,
    "public_storage_requires_owner": True,
    "issue_labels": ["cloud-governance", "cost-drift"],
}


def load_policy(path: str | Path) -> dict[str, Any]:
    policy = DEFAULT_POLICY.copy()
    text = Path(path).read_text(encoding="utf-8")
    policy.update(_parse_simple_yaml(text))
    return policy


def _parse_simple_yaml(text: str) -> dict[str, Any]:
    data: dict[str, Any] = {}
    current_key: str | None = None

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].rstrip()
        if not line.strip():
            continue

        if line.startswith("  - "):
            if current_key is None:
                raise ValueError(f"List item without a key: {raw_line}")
            data.setdefault(current_key, []).append(_parse_scalar(line[4:].strip()))
            continue

        if ":" not in line:
            raise ValueError(f"Unsupported policy line: {raw_line}")

        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        current_key = key
        data[key] = [] if value == "" else _parse_scalar(value)

    return data


def _parse_scalar(value: str) -> Any:
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False

    try:
        return int(value)
    except ValueError:
        pass

    try:
        return float(value)
    except ValueError:
        return value.strip("\"'")
