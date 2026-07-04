"""Brainstorm skill — design-first approach."""
from nexus.skills.base import Skill


class BrainstormSkill(Skill):
    name = "brainstorm"
    description = "Design approach: clarify requirements, explore alternatives, create specification"
    triggers = ["brainstorm", "спроектируй", "придумай", "создай план", "design"]

    def execute(self, task: str = "", **kwargs) -> dict:
        if not task:
            return {"status": "error", "error": "No task specified"}

        # Step 1: Clarify requirements
        clarifications = self._clarify(task)

        # Step 2: Explore alternatives
        alternatives = self._explore(task, clarifications)

        # Step 3: Create specification
        spec = self._create_spec(task, clarifications, alternatives)

        return {
            "status": "ok",
            "task": task,
            "clarifications": clarifications,
            "alternatives": alternatives,
            "spec": spec,
        }

    def _clarify(self, task: str) -> list[str]:
        """Generate clarifying questions."""
        questions = []
        if "?" not in task and len(task) < 50:
            questions.append("What is the primary goal?")
            questions.append("Who is the target user?")
            questions.append("What are the constraints?")
        return questions

    def _explore(self, task: str, clarifications: list[str]) -> list[dict]:
        """Explore alternative approaches."""
        return [
            {"approach": "Simple", "pros": "Fast to implement", "cons": "Limited features"},
            {"approach": "Comprehensive", "pros": "Full-featured", "cons": "More complex"},
        ]

    def _create_spec(self, task: str, clarifications: list[str], alternatives: list[dict]) -> dict:
        """Create a specification."""
        return {
            "title": task,
            "requirements": clarifications,
            "chosen_approach": alternatives[0]["approach"] if alternatives else "Simple",
            "success_criteria": ["Working implementation", "Tests pass", "Documentation"],
        }
