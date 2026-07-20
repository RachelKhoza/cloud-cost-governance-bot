import csv
from pathlib import Path
from typing import Iterable

from .models import CloudResource, Finding


PUBLIC_STORAGE_TYPES = {"storage_account", "s3_bucket", "blob_container"}


def load_resources(paths: Iterable[str | Path]) -> list[CloudResource]:
    resources: list[CloudResource] = []
    for path in paths:
        with Path(path).open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                resources.append(_resource_from_row(row))
    return resources


def evaluate_resources(resources: Iterable[CloudResource], policy: dict) -> list[Finding]:
    findings: list[Finding] = []
    required_tags = policy.get("required_tags", [])
    allowed_environments = set(policy.get("allowed_environments", []))
    max_idle_days = int(policy.get("max_idle_days", 14))
    budget_warning_percent = float(policy.get("budget_warning_percent", 80))

    for resource in resources:
        findings.extend(_required_tag_findings(resource, required_tags))
        findings.extend(_environment_findings(resource, allowed_environments))
        findings.extend(_idle_findings(resource, max_idle_days))
        findings.extend(_budget_findings(resource, budget_warning_percent))
        findings.extend(_public_storage_findings(resource, policy))

    return sorted(findings, key=lambda item: (_severity_rank(item.severity), item.provider, item.resource_name))


def _resource_from_row(row: dict[str, str]) -> CloudResource:
    return CloudResource(
        provider=row.get("provider", "").strip().lower(),
        resource_id=row.get("resource_id", "").strip(),
        name=row.get("name", "").strip(),
        resource_type=row.get("resource_type", "").strip().lower(),
        region=row.get("region", "").strip(),
        owner=row.get("owner", "").strip(),
        cost_center=row.get("cost_center", "").strip(),
        environment=row.get("environment", "").strip().lower(),
        monthly_cost=_to_float(row.get("monthly_cost", "0")),
        monthly_budget=_to_float(row.get("monthly_budget", "0")),
        last_seen_days=_to_int(row.get("last_seen_days", "0")),
        public_access=_to_bool(row.get("public_access", "false")),
    )


def _required_tag_findings(resource: CloudResource, required_tags: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    for tag in required_tags:
        value = getattr(resource, tag, "")
        if not str(value).strip():
            findings.append(
                Finding(
                    severity="low",
                    provider=resource.provider,
                    resource_id=resource.resource_id,
                    resource_name=resource.name,
                    category="missing-tag",
                    message=f"Missing required tag: {tag}.",
                    recommendation=f"Add a valid {tag} value to the inventory source.",
                )
            )
    return findings


def _environment_findings(resource: CloudResource, allowed_environments: set[str]) -> list[Finding]:
    if resource.environment and resource.environment not in allowed_environments:
        return [
            Finding(
                severity="medium",
                provider=resource.provider,
                resource_id=resource.resource_id,
                resource_name=resource.name,
                category="invalid-environment",
                message=f'Environment value "{resource.environment}" is not allowed by policy.',
                recommendation=f"Use one of: {', '.join(sorted(allowed_environments))}.",
            )
        ]
    return []


def _idle_findings(resource: CloudResource, max_idle_days: int) -> list[Finding]:
    if resource.last_seen_days > max_idle_days:
        return [
            Finding(
                severity="medium",
                provider=resource.provider,
                resource_id=resource.resource_id,
                resource_name=resource.name,
                category="idle-resource",
                message=f"Resource has not been observed for {resource.last_seen_days} days.",
                recommendation="Stop, resize, remove, or document the business reason for keeping it.",
            )
        ]
    return []


def _budget_findings(resource: CloudResource, budget_warning_percent: float) -> list[Finding]:
    if resource.monthly_budget <= 0:
        return []

    usage_percent = (resource.monthly_cost / resource.monthly_budget) * 100
    if usage_percent >= budget_warning_percent:
        return [
            Finding(
                severity="medium",
                provider=resource.provider,
                resource_id=resource.resource_id,
                resource_name=resource.name,
                category="budget",
                message=f"Monthly cost is {usage_percent:.1f}% of the configured budget.",
                recommendation="Review sizing, reservation coverage, schedule, and owner approval.",
            )
        ]
    return []


def _public_storage_findings(resource: CloudResource, policy: dict) -> list[Finding]:
    if not policy.get("public_storage_requires_owner", True):
        return []
    if resource.resource_type not in PUBLIC_STORAGE_TYPES or not resource.public_access:
        return []
    if resource.owner:
        return []
    return [
        Finding(
            severity="high",
            provider=resource.provider,
            resource_id=resource.resource_id,
            resource_name=resource.name,
            category="public-storage",
            message="Public storage is enabled without an owner value.",
            recommendation="Assign an owner, validate business need, and review public access settings.",
        )
    ]


def _severity_rank(severity: str) -> int:
    return {"high": 0, "medium": 1, "low": 2}.get(severity, 3)


def _to_bool(value: str) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def _to_float(value: str) -> float:
    return float(str(value or 0).strip() or 0)


def _to_int(value: str) -> int:
    return int(float(str(value or 0).strip() or 0))
