"""Debug skill — systematic debugging workflow."""
from nexus.skills.base import Skill


class DebugSkill(Skill):
    name = "debug"
    description = "Systematic debugging: reproduce, isolate, fix, verify"
    triggers = ["debug", "отладка", "найди баг", "почему не работает", "why broken"]

    def execute(self, error: str = "", context: str = "", **kwargs) -> dict:
        if not error and not context:
            return {"status": "error", "error": "Provide error message or context"}

        workflow = {
            "phase": "REPRODUCE",
            "steps": [
                {
                    "phase": "REPRODUCE",
                    "action": "Confirm the bug exists",
                    "checklist": [
                        "Run the exact command that fails",
                        "Note the exact error message",
                        "Note the environment (OS, Python version, etc.)",
                    ],
                },
                {
                    "phase": "ISOLATE",
                    "action": "Find the minimal reproduction",
                    "checklist": [
                        "Remove unrelated code until bug disappears",
                        "Binary search through recent changes",
                        "Check logs for clues",
                    ],
                },
                {
                    "phase": "FIX",
                    "action": "Implement the fix",
                    "checklist": [
                        "Write a test that reproduces the bug",
                        "Make the test pass with minimal changes",
                        "Don't fix more than necessary",
                    ],
                },
                {
                    "phase": "VERIFY",
                    "action": "Confirm the fix works",
                    "checklist": [
                        "Run the original failing command",
                        "Run all tests",
                        "Check for regressions",
                    ],
                },
            ],
            "error": error,
            "context": context,
        }

        return {"status": "ok", "workflow": workflow}
