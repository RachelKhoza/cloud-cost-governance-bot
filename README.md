# Cloud Cost Governance Bot

Python automation that turns cloud inventory exports into governance and FinOps findings.

The project reads anonymised Azure and AWS inventory CSVs, applies policy rules, produces a markdown report, and prepares GitHub issue payloads in dry-run mode. It is designed to show practical platform controls: ownership, tagging, budget drift, idle resources, and security hygiene.

## What it checks

- Missing ownership and cost tags.
- Invalid environment labels.
- Resources idle longer than the policy threshold.
- Spend that is close to or above the monthly budget.
- Public storage resources without clear ownership.

## Quick start

```bash
PYTHONPATH=src python3 -m cloud_cost_governance_bot scan \
  --policy config/policy.yml \
  --inputs samples/azure_inventory.csv samples/aws_inventory.csv \
  --report reports/generated-governance-report.md \
  --issues-dry-run reports/dry-run-issues.json
```

Run the tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Repository layout

```text
config/policy.yml                 Policy rules for tags, budgets, idle days, and public storage
docs/github-actions/ci.yml         GitHub Actions workflow template
samples/                          Anonymised cloud inventory exports
reports/sample-governance-report.md
reports/sample-dry-run-issues.json
src/cloud_cost_governance_bot/     Scanner, report, and issue payload code
tests/                            Unit tests for policy and reporting behavior
```

## GitHub issue dry-run

By default, the tool does not create issues. It writes the issue title, labels, and body to a JSON file so the action can be reviewed before any API call is made.

```bash
PYTHONPATH=src python3 -m cloud_cost_governance_bot scan --issues-dry-run reports/dry-run-issues.json
```

To create real issues, set `GITHUB_TOKEN` and pass both `--repo owner/repo` and `--create-issues`.

## Example output

The generated report groups findings by severity and gives each team a direct remediation action.

```markdown
| Severity | Provider | Resource | Category | Finding |
| --- | --- | --- | --- | --- |
| high | aws | prod-public-logs | public-storage | Public storage needs an owner and review |
```

## Why this matters

Cloud cost control is also governance work. This project shows how platform teams can make drift visible before it becomes an audit, finance, or operational issue.
