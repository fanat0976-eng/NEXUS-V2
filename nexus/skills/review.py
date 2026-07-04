"""Review skill — code review checklist."""
from nexus.skills.base import Skill


class ReviewSkill(Skill):
    name = "review"
    description = "Code review: check for bugs, security, performance, style"
    triggers = ["review", "проверь", "re code", "code review", "ревью"]

    def execute(self, code: str = "", file: str = "", **kwargs) -> dict:
        issues = []

        if code:
            issues.extend(self._check_code(code))
        elif file:
            try:
                with open(file, "r", encoding="utf-8") as f:
                    content = f.read()
                issues.extend(self._check_code(content))
            except Exception as e:
                return {"status": "error", "error": str(e)}
        else:
            return {"status": "error", "error": "Provide code or file path"}

        severity_counts = {"critical": 0, "warning": 0, "info": 0}
        for issue in issues:
            severity_counts[issue["severity"]] = severity_counts.get(issue["severity"], 0) + 1

        return {
            "status": "ok",
            "issues": issues,
            "total": len(issues),
            "severity": severity_counts,
            "verdict": "PASS" if severity_counts["critical"] == 0 else "FAIL",
        }

    def _check_code(self, code: str) -> list[dict]:
        """Check code for common issues."""
        issues = []
        lines = code.split("\n")

        for i, line in enumerate(lines, 1):
            # Security checks
            if "eval(" in line:
                issues.append({"line": i, "severity": "critical", "type": "security", "message": "eval() is dangerous"})
            if "exec(" in line:
                issues.append({"line": i, "severity": "critical", "type": "security", "message": "exec() is dangerous"})
            if "shell=True" in line:
                issues.append({"line": i, "severity": "critical", "type": "security", "message": "shell=True enables injection"})
            if "os.system(" in line:
                issues.append({"line": i, "severity": "critical", "type": "security", "message": "os.system() enables injection"})
            if "password" in line.lower() and "=" in line:
                issues.append({"line": i, "severity": "warning", "type": "security", "message": "Hardcoded password?"})

            # Style checks
            if len(line) > 120:
                issues.append({"line": i, "severity": "info", "type": "style", "message": "Line >120 chars"})
            if "TODO" in line or "FIXME" in line:
                issues.append({"line": i, "severity": "info", "type": "todo", "message": "Unresolved TODO/FIXME"})

            # Bug patterns
            if "except:" in line and "pass" in lines[i] if i < len(lines) else False:
                issues.append({"line": i, "severity": "warning", "type": "bug", "message": "Bare except with pass"})

        return issues
