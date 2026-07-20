from collections import Counter

from .models import CloudResource, Finding


def render_markdown_report(resources: list[CloudResource], findings: list[Finding]) -> str:
    counts = Counter(finding.severity for finding in findings)
    lines = [
        "# Cloud Cost Governance Report",
        "",
        f"Scanned {len(resources)} resources and found {len(findings)} governance items.",
        "",
        "## Summary",
        "",
        "| Severity | Count |",
        "| --- | ---: |",
    ]

    for severity in ("high", "medium", "low"):
        lines.append(f"| {severity} | {counts.get(severity, 0)} |")

    lines.extend(
        [
            "",
            "## Findings",
            "",
            "| Severity | Provider | Resource | Category | Finding |",
            "| --- | --- | --- | --- | --- |",
        ]
    )

    for finding in findings:
        lines.append(
            "| "
            + " | ".join(
                [
                    finding.severity,
                    finding.provider,
                    finding.resource_name,
                    finding.category,
                    finding.message,
                ]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Next actions",
            "",
            "1. Assign owners to public storage and review access requirements.",
            "2. Stop, resize, or justify idle resources older than the configured threshold.",
            "3. Review resources above the budget warning threshold.",
            "4. Fix required tags before the next inventory export.",
            "",
        ]
    )
    return "\n".join(lines)
