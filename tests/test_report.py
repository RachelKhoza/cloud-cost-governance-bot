import unittest

from cloud_cost_governance_bot.models import CloudResource, Finding
from cloud_cost_governance_bot.report import render_markdown_report


class ReportTests(unittest.TestCase):
    def test_report_contains_summary_and_finding_table(self):
        report = render_markdown_report(
            [
                CloudResource(
                    provider="azure",
                    resource_id="r1",
                    name="vm-dev",
                    resource_type="virtual_machine",
                    region="westeurope",
                    owner="team",
                    cost_center="cc-1201",
                    environment="dev",
                    monthly_cost=10,
                    monthly_budget=100,
                    last_seen_days=1,
                    public_access=False,
                )
            ],
            [
                Finding(
                    severity="medium",
                    provider="azure",
                    resource_id="r1",
                    resource_name="vm-dev",
                    category="budget",
                    message="Monthly cost is 90.0% of the configured budget.",
                    recommendation="Review sizing.",
                )
            ],
        )

        self.assertIn("Scanned 1 resources", report)
        self.assertIn("| medium | 1 |", report)
        self.assertIn("| medium | azure | vm-dev | budget |", report)


if __name__ == "__main__":
    unittest.main()
