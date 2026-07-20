import unittest

from cloud_cost_governance_bot.policy import _parse_simple_yaml


class PolicyParserTests(unittest.TestCase):
    def test_parses_lists_numbers_and_booleans(self):
        parsed = _parse_simple_yaml(
            """
required_tags:
  - owner
  - cost_center
max_idle_days: 14
public_storage_requires_owner: true
"""
        )

        self.assertEqual(parsed["required_tags"], ["owner", "cost_center"])
        self.assertEqual(parsed["max_idle_days"], 14)
        self.assertTrue(parsed["public_storage_requires_owner"])


if __name__ == "__main__":
    unittest.main()
