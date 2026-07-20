import unittest

from cloud_cost_governance_bot.models import CloudResource
from cloud_cost_governance_bot.scanner import evaluate_resources


class ScannerTests(unittest.TestCase):
    def test_missing_owner_creates_tag_finding(self):
        findings = evaluate_resources(
            [
                CloudResource(
                    provider="azure",
                    resource_id="r1",
                    name="vm-dev",
                    resource_type="virtual_machine",
                    region="westeurope",
                    owner="",
                    cost_center="cc-1201",
                    environment="dev",
                    monthly_cost=10,
                    monthly_budget=100,
                    last_seen_days=1,
                    public_access=False,
                )
            ],
            {
                "required_tags": ["owner", "cost_center", "environment"],
                "allowed_environments": ["dev", "test", "prod"],
                "max_idle_days": 14,
                "budget_warning_percent": 80,
                "public_storage_requires_owner": True,
            },
        )

        self.assertEqual(findings[0].category, "missing-tag")
        self.assertIn("owner", findings[0].message)

    def test_budget_threshold_creates_budget_finding(self):
        findings = evaluate_resources(
            [
                CloudResource(
                    provider="aws",
                    resource_id="r2",
                    name="reporting-db",
                    resource_type="rds",
                    region="eu-west-1",
                    owner="analytics",
                    cost_center="cc-3309",
                    environment="prod",
                    monthly_cost=90,
                    monthly_budget=100,
                    last_seen_days=1,
                    public_access=False,
                )
            ],
            {
                "required_tags": ["owner", "cost_center", "environment"],
                "allowed_environments": ["dev", "test", "prod"],
                "max_idle_days": 14,
                "budget_warning_percent": 80,
                "public_storage_requires_owner": True,
            },
        )

        self.assertEqual(findings[0].category, "budget")
        self.assertIn("90.0%", findings[0].message)

    def test_public_storage_without_owner_is_high(self):
        findings = evaluate_resources(
            [
                CloudResource(
                    provider="aws",
                    resource_id="bucket",
                    name="prod-public-logs",
                    resource_type="s3_bucket",
                    region="eu-west-1",
                    owner="",
                    cost_center="cc-2204",
                    environment="prod",
                    monthly_cost=25,
                    monthly_budget=100,
                    last_seen_days=1,
                    public_access=True,
                )
            ],
            {
                "required_tags": ["owner", "cost_center", "environment"],
                "allowed_environments": ["dev", "test", "prod"],
                "max_idle_days": 14,
                "budget_warning_percent": 80,
                "public_storage_requires_owner": True,
            },
        )

        categories = {finding.category for finding in findings}
        self.assertIn("public-storage", categories)
        self.assertEqual(findings[0].severity, "high")


if __name__ == "__main__":
    unittest.main()
