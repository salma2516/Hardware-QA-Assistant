
from tools.hardware import (
    ALLOWED_COMMANDS,
    run_hardware_tool,
    collect_motherboard,
)


def test_allowed_commands():
    """Only predefined hardware tools should be registered."""

    assert "cpu" in ALLOWED_COMMANDS
    assert "memory" in ALLOWED_COMMANDS
    assert "storage" in ALLOWED_COMMANDS
    assert "gpu" in ALLOWED_COMMANDS


def test_unauthorized_command_is_blocked(monkeypatch):
    """An unauthorized command must never execute."""

    def fake_run(*args, **kwargs):
        raise AssertionError("Unauthorized command was executed!")

    monkeypatch.setattr("tools.hardware.subprocess.run", fake_run)

    result = run_hardware_tool("rm")

    assert result["success"] is False
    assert "not allowed" in result["error"]


def test_valid_tool_uses_safe_execution(monkeypatch):
    """Approved commands must execute without a shell."""

    captured = {}

    class FakeResult:
        returncode = 0
        stdout = "Test CPU output"
        stderr = ""

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["kwargs"] = kwargs
        return FakeResult()

    monkeypatch.setattr("tools.hardware.subprocess.run", fake_run)

    result = run_hardware_tool("cpu")

    assert result["success"] is True
    assert result["output"] == "Test CPU output"
    assert captured["kwargs"]["shell"] is False
    assert captured["kwargs"]["timeout"] == 10


def test_motherboard_returns_expected_fields():
    """Motherboard collection should return all expected fields."""

    result = collect_motherboard()

    expected_fields = [
        "manufacturer",
        "model",
        "version",
        "bios_vendor",
        "bios_version",
        "bios_date",
    ]

    for field in expected_fields:
        assert field in result
