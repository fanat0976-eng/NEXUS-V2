"""Plan skill — task decomposition into steps."""
from nexus.skills.base import Skill


class PlanSkill(Skill):
    name = "plan"
    description = "Decompose a task into actionable steps with file paths and verification"
    triggers = ["plan", "запланируй", "разбей на шаги", "этапы"]

    def execute(self, task: str = "", **kwargs) -> dict:
        if not task:
            return {"status": "error", "error": "No task specified"}

        steps = self._decompose(task)

        return {
            "status": "ok",
            "task": task,
            "steps": steps,
            "total_steps": len(steps),
            "estimated_time": f"{len(steps) * 5} minutes",
        }

    def _decompose(self, task: str) -> list[dict]:
        """Break task into concrete steps."""
        # Simple decomposition based on task keywords
        steps = []

        if any(w in task.lower() for w in ["create", "создай", "новый", "new"]):
            steps.append({"step": 1, "action": "Define requirements", "files": [], "verify": "Requirements documented"})
            steps.append({"step": 2, "action": "Create project structure", "files": ["main.py"], "verify": "Files exist"})
            steps.append({"step": 3, "action": "Implement core logic", "files": ["core/*.py"], "verify": "Unit tests pass"})
            steps.append({"step": 4, "action": "Add tests", "files": ["tests/*.py"], "verify": "All tests pass"})
            steps.append({"step": 5, "action": "Document", "files": ["README.md"], "verify": "README complete"})

        elif any(w in task.lower() for w in ["fix", "исправь", "bug", "баг"]):
            steps.append({"step": 1, "action": "Reproduce the bug", "files": [], "verify": "Bug confirmed"})
            steps.append({"step": 2, "action": "Find root cause", "files": [], "verify": "Cause identified"})
            steps.append({"step": 3, "action": "Write failing test", "files": ["tests/test_bug.py"], "verify": "Test fails"})
            steps.append({"step": 4, "action": "Implement fix", "files": [], "verify": "Test passes"})
            steps.append({"step": 5, "action": "Verify no regressions", "files": [], "verify": "All tests pass"})

        elif any(w in task.lower() for w in ["refactor", "рефактор", "clean", "почисти"]):
            steps.append({"step": 1, "action": "Run existing tests", "files": [], "verify": "Baseline passing"})
            steps.append({"step": 2, "action": "Identify code smells", "files": [], "verify": "Issues documented"})
            steps.append({"step": 3, "action": "Refactor incrementally", "files": [], "verify": "Each change testable"})
            steps.append({"step": 4, "action": "Run tests after each change", "files": [], "verify": "No regressions"})

        else:
            steps.append({"step": 1, "action": "Understand the task", "files": [], "verify": "Task clear"})
            steps.append({"step": 2, "action": "Implement solution", "files": [], "verify": "Solution works"})
            steps.append({"step": 3, "action": "Test and verify", "files": [], "verify": "Tests pass"})

        return steps
