from unittest.mock import patch

import pytest

from src.handler import is_dry_run, lambda_handler


def test_dry_run_is_on_by_default(monkeypatch):
    monkeypatch.delenv("DRY_RUN", raising=False)
    assert is_dry_run({}) is True


def test_dry_run_turns_off_only_when_event_says_false(monkeypatch):
    monkeypatch.delenv("DRY_RUN", raising=False)
    assert is_dry_run({"dry_run": False}) is False
    assert is_dry_run({"dry_run": "false"}) is False
    assert is_dry_run({"dry_run": "banana"}) is True


def test_environment_setting_is_used_when_event_is_silent(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "false")
    assert is_dry_run({}) is False
    assert is_dry_run({"dry_run": True}) is True


def test_handler_rejects_missing_or_unknown_action():
    with pytest.raises(ValueError):
        lambda_handler({}, None)
    with pytest.raises(ValueError):
        lambda_handler({"action": "delete"}, None)


@patch("src.handler.boto3.client")
@patch("src.handler.run_action")
def test_handler_passes_action_and_dry_run_to_run_action(mock_run, mock_client, monkeypatch):
    monkeypatch.delenv("DRY_RUN", raising=False)
    mock_run.return_value = []
    result = lambda_handler({"action": "stop"}, None)
    mock_run.assert_called_once_with(mock_client.return_value, "stop", dry_run=True)
    assert result == {"action": "stop", "dry_run": True, "changed": []}
