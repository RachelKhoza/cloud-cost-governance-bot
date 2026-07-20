import json
import os
import urllib.request
from pathlib import Path

from .models import Finding


def build_issue_payloads(findings: list[Finding], labels: list[str]) -> list[dict[str, object]]:
    payloads = []
    for finding in findings:
        title = f"[{finding.severity.upper()}] {finding.provider} {finding.category}: {finding.resource_name}"
        body = "\n".join(
            [
                f"Resource: `{finding.resource_name}`",
                f"Provider: `{finding.provider}`",
                f"Resource ID: `{finding.resource_id}`",
                f"Category: `{finding.category}`",
                "",
                "Finding:",
                finding.message,
                "",
                "Recommended action:",
                finding.recommendation,
            ]
        )
        payloads.append({"title": title, "body": body, "labels": labels})
    return payloads


def write_dry_run_payloads(path: str | Path, payloads: list[dict[str, object]]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payloads, indent=2) + "\n", encoding="utf-8")


def create_github_issues(repository: str, payloads: list[dict[str, object]]) -> None:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required when --create-issues is used.")

    for payload in payloads:
        request = urllib.request.Request(
            f"https://api.github.com/repos/{repository}/issues",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=15) as response:
            if response.status >= 300:
                raise RuntimeError(f"GitHub issue creation failed with HTTP {response.status}.")
