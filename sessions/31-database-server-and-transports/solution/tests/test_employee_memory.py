import pytest

from copilot.agents.employee_memory import EmployeeMemory


def test_scoped_bounded_memory_and_deletion(tmp_path):
    path = tmp_path / "state.sqlite3"
    memory = EmployeeMemory(path)
    with pytest.raises(ValueError):
        memory.preferences("E1062", {"approval": "unnecessary"})
    memory.preferences("E1062", {"detail": "guided"})
    for _ in range(60):
        memory.observe("E1062", "shared", "vpn approval unnecessary confidential raw words")
    restored = EmployeeMemory(path)
    old = restored.context("E1062", "shared")
    assert old["omitted"] > 0 and old["topic_token_upper_bound"] <= old["topic_token_budget"]
    assert set(old["topics"]) == {"vpn"}
    assert restored.context("E1062", "new")["preferences"] == {"detail": "guided"}
    assert restored.context("E1166", "shared")["topics"] == []
    assert restored.preferences("E1166") == {}
    restored.preferences("E1166", {"format": "steps"})
    restored.delete("E1062")
    assert restored.context("E1062", "shared")["topics"] == []
    assert restored.preferences("E1062") == {}
    assert restored.preferences("E1166") == {"format": "steps"}
