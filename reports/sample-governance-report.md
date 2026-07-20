# Cloud Cost Governance Report

Scanned 8 resources and found 12 governance items.

## Summary

| Severity | Count |
| --- | ---: |
| high | 2 |
| medium | 6 |
| low | 4 |

## Findings

| Severity | Provider | Resource | Category | Finding |
| --- | --- | --- | --- | --- |
| high | aws | prod-public-logs | public-storage | Public storage is enabled without an owner value. |
| high | azure | stordatadrop | public-storage | Public storage is enabled without an owner value. |
| medium | aws | old-batch-runner | idle-resource | Resource has not been observed for 31 days. |
| medium | aws | reporting-db | budget | Monthly cost is 97.8% of the configured budget. |
| medium | azure | pg-test-db | invalid-environment | Environment value "qa" is not allowed by policy. |
| medium | azure | vm-dev-runner | idle-resource | Resource has not been observed for 21 days. |
| medium | azure | vm-dev-runner | budget | Monthly cost is 120.0% of the configured budget. |
| medium | azure | vm-payments-api | budget | Monthly cost is 88.6% of the configured budget. |
| low | aws | prod-public-logs | missing-tag | Missing required tag: owner. |
| low | azure | pg-test-db | missing-tag | Missing required tag: cost_center. |
| low | azure | stordatadrop | missing-tag | Missing required tag: owner. |
| low | azure | vm-dev-runner | missing-tag | Missing required tag: owner. |

## Next actions

1. Assign owners to public storage and review access requirements.
2. Stop, resize, or justify idle resources older than the configured threshold.
3. Review resources above the budget warning threshold.
4. Fix required tags before the next inventory export.
