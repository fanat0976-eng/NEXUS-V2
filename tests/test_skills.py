"""Tests for NEXUS skills — brainstorm, plan, TDD, review, debug."""
import pytest
from nexus.skills.brainstorm import BrainstormSkill
from nexus.skills.plan import PlanSkill
from nexus.skills.tdd import TDDSkill
from nexus.skills.review import ReviewSkill
from nexus.skills.debug import DebugSkill


# === Brainstorm Tests ===

def test_brainstorm_no_task():
    skill = BrainstormSkill()
    result = skill.execute()
    assert result["status"] == "error"


def test_brainstorm_with_task():
    skill = BrainstormSkill()
    result = skill.execute(task="Create a web scraper")
    assert result["status"] == "ok"
    assert result["task"] == "Create a web scraper"
    assert len(result["spec"]["success_criteria"]) > 0


def test_brainstorm_can_handle():
    skill = BrainstormSkill()
    assert skill.can_handle("brainstorm this idea")
    assert skill.can_handle("спроектируй систему")
    assert not skill.can_handle("fix the bug")


# === Plan Tests ===

def test_plan_no_task():
    skill = PlanSkill()
    result = skill.execute()
    assert result["status"] == "error"


def test_plan_create():
    skill = PlanSkill()
    result = skill.execute(task="Create a new API endpoint")
    assert result["status"] == "ok"
    assert result["total_steps"] >= 4


def test_plan_fix():
    skill = PlanSkill()
    result = skill.execute(task="Fix the login bug")
    assert result["status"] == "ok"
    assert result["total_steps"] >= 4


def test_plan_refactor():
    skill = PlanSkill()
    result = skill.execute(task="Refactor the database module")
    assert result["status"] == "ok"
    assert result["total_steps"] >= 3


def test_plan_can_handle():
    skill = PlanSkill()
    assert skill.can_handle("plan the implementation")
    assert skill.can_handle("запланируй задачу")
    assert not skill.can_handle("write code")


# === TDD Tests ===

def test_tdd_no_task():
    skill = TDDSkill()
    result = skill.execute()
    assert result["status"] == "error"


def test_tdd_workflow():
    skill = TDDSkill()
    result = skill.execute(task="Implement user authentication")
    assert result["status"] == "ok"
    assert len(result["workflow"]["steps"]) == 3
    assert result["workflow"]["steps"][0]["phase"] == "RED"
    assert result["workflow"]["steps"][1]["phase"] == "GREEN"
    assert result["workflow"]["steps"][2]["phase"] == "REFACTOR"


def test_tdd_rules():
    skill = TDDSkill()
    result = skill.execute(task="test")
    assert len(result["workflow"]["rules"]) == 4


def test_tdd_can_handle():
    skill = TDDSkill()
    assert skill.can_handle("tdd approach")
    assert skill.can_handle("напиши тесты")
    assert not skill.can_handle("debug this")


# === Review Tests ===

def test_review_no_input():
    skill = ReviewSkill()
    result = skill.execute()
    assert result["status"] == "error"


def test_review_clean_code():
    skill = ReviewSkill()
    result = skill.execute(code="x = 1\nprint(x)")
    assert result["status"] == "ok"
    assert result["verdict"] == "PASS"


def test_review_dangerous_code():
    skill = ReviewSkill()
    result = skill.execute(code="import os\nos.system('rm -rf /')")
    assert result["status"] == "ok"
    assert result["severity"]["critical"] > 0
    assert result["verdict"] == "FAIL"


def test_review_eval():
    skill = ReviewSkill()
    result = skill.execute(code="result = eval(user_input)")
    assert result["status"] == "ok"
    assert any(i["type"] == "security" for i in result["issues"])


def test_review_long_lines():
    skill = ReviewSkill()
    long_line = "x = " + "a" * 130
    result = skill.execute(code=long_line)
    assert any(i["type"] == "style" for i in result["issues"])


def test_review_can_handle():
    skill = ReviewSkill()
    assert skill.can_handle("review this code")
    assert skill.can_handle("проверь код")
    assert not skill.can_handle("write code")


# === Debug Tests ===

def test_debug_no_input():
    skill = DebugSkill()
    result = skill.execute()
    assert result["status"] == "error"


def test_debug_with_error():
    skill = DebugSkill()
    result = skill.execute(error="TypeError: unsupported operand")
    assert result["status"] == "ok"
    assert result["workflow"]["error"] == "TypeError: unsupported operand"
    assert len(result["workflow"]["steps"]) == 4


def test_debug_with_context():
    skill = DebugSkill()
    result = skill.execute(context="Login form doesn't submit")
    assert result["status"] == "ok"
    assert result["workflow"]["steps"][0]["phase"] == "REPRODUCE"


def test_debug_can_handle():
    skill = DebugSkill()
    assert skill.can_handle("debug this error")
    assert skill.can_handle("почему не работает")
    assert not skill.can_handle("write code")
