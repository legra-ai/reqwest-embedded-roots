"""Dependabot merges must use the dedicated App without release authority."""
from pathlib import Path
import unittest


class DependabotPolicyTests(unittest.TestCase):
    def test_shared_actions_are_grouped_for_version_updates(self):
        root = Path(__file__).resolve().parents[1]
        config = (root / ".github/dependabot.yml").read_text()
        cargo, actions = config.split("package-ecosystem: github-actions", 1)
        self.assertIn("security:\n        applies-to: security-updates\n"
                      "        patterns: ['*']", cargo)
        self.assertIn("shared-policy-actions:\n"
                      "        applies-to: version-updates\n"
                      "        patterns: ['legra-ai/github-actions*']", actions)
        self.assertIn("prefix: ci\n      include: scope", actions)

    def test_updates_are_scheduled_every_day(self):
        root = Path(__file__).resolve().parents[1]
        config = (root / ".github/dependabot.yml").read_text()
        for ecosystem in ("cargo", "github-actions"):
            with self.subTest(ecosystem=ecosystem):
                section = config.split(f"package-ecosystem: {ecosystem}", 1)[1]
                section = section.split("  - package-ecosystem:", 1)[0]
                self.assertIn(
                    'schedule:\n      interval: cron\n'
                    '      cronjob: "6 14 * * *"\n      timezone: Etc/UTC',
                    section,
                )

    def test_dedicated_merge_identity(self):
        root = Path(__file__).resolve().parents[1]
        path = root / ".github/workflows/dependabot-merge.yml"
        self.assertTrue(path.exists(), "A trusted completed-CI handler is required")
        workflow = path.read_text()
        self.assertNotIn("secrets.RELEASE_WRITER_APP_", workflow)
        self.assertIn("app-id: ${{ secrets.RELEASE_MERGER_APP_ID }}", workflow)
        self.assertIn("private-key: ${{ secrets.RELEASE_MERGER_APP_KEY }}", workflow)
        action = workflow.split("merge-tested-dependabot@", 1)[1]
        self.assertIn("app-id: ${{ secrets.RELEASE_MERGER_APP_ID }}", action)
        self.assertIn("workflow_run:", workflow)
        self.assertNotIn("pull_request_target:", workflow)


if __name__ == "__main__":
    unittest.main()
