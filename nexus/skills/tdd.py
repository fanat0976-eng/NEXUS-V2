"""TDD skill — test-driven development workflow."""
from nexus.skills.base import Skill


class TDDSkill(Skill):
    name = "tdd"
    description = "Test-driven development: write failing test, make it pass, refactor"
    triggers = ["tdd", "тестируй", "напиши тест", "test driven", "red green refactor"]

    def execute(self, task: str = "", **kwargs) -> dict:
        if not task:
            return {"status": "error", "error": "No task specified"}

        workflow = {
            "phase": "RED",
            "steps": [
                {"phase": "RED", "action": "Write a failing test", "command": "pytest tests/ -x"},
                {"phase": "GREEN", "action": "Write minimal code to pass", "command": "pytest tests/ -x"},
                {"phase": "REFACTOR", "action": "Clean up while tests pass", "command": "pytest tests/"},
            ],
            "rules": [
                "Never write production code without a failing test first",
                "Write the smallest change that makes the test pass",
                "Refactor only when all tests are green",
                "Delete code written before its test",
            ],
            "anti_patterns": [
                "Writing implementation before test",
                "Making test too broad",
                "Skipping refactor phase",
                "Not committing after each phase",
            ],
        }

        return {"status": "ok", "task": task, "workflow": workflow}
