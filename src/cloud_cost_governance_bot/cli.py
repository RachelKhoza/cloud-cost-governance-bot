import argparse
from pathlib import Path

from .issues import build_issue_payloads, create_github_issues, write_dry_run_payloads
from .policy import load_policy
from .report import render_markdown_report
from .scanner import evaluate_resources, load_resources


DEFAULT_INPUTS = ["samples/azure_inventory.csv", "samples/aws_inventory.csv"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan cloud inventory exports for governance drift.")
    subparsers = parser.add_subparsers(dest="command")

    scan = subparsers.add_parser("scan", help="Scan CSV exports and generate a report.")
    scan.add_argument("--policy", default="config/policy.yml")
    scan.add_argument("--inputs", nargs="+", default=DEFAULT_INPUTS)
    scan.add_argument("--report", default="reports/generated-governance-report.md")
    scan.add_argument("--issues-dry-run", default="reports/dry-run-issues.json")
    scan.add_argument("--repo", help="GitHub repo in owner/name form for live issue creation.")
    scan.add_argument("--create-issues", action="store_true", help="Create GitHub issues instead of dry-run only.")

    args = parser.parse_args(argv)
    if args.command not in {"scan"}:
        parser.print_help()
        return 2

    policy = load_policy(args.policy)
    resources = load_resources(args.inputs)
    findings = evaluate_resources(resources, policy)
    report = render_markdown_report(resources, findings)

    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")

    payloads = build_issue_payloads(findings, policy.get("issue_labels", []))
    write_dry_run_payloads(args.issues_dry_run, payloads)

    if args.create_issues:
        if not args.repo:
            raise SystemExit("--repo owner/name is required with --create-issues.")
        create_github_issues(args.repo, payloads)

    print(f"Scanned {len(resources)} resources")
    print(f"Findings: {len(findings)}")
    print(f"Report: {report_path}")
    print(f"Issue dry-run: {args.issues_dry_run}")
    return 0
