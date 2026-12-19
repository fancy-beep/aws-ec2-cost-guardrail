from unittest.mock import MagicMock

import pytest

from src.ec2_guardrail import run_action, start_instances, stop_instances

SAMPLE_PAGE = {
    "Reservations": [
        {"Instances": [{"InstanceId": "i-0aaa111"}, {"InstanceId": "i-0bbb222"}]}
    ]
}


def test_stop_in_dry_run_does_not_call_aws():
    ec2 = MagicMock()
    result = stop_instances(ec2, ["i-0aaa111"], dry_run=True)
    ec2.stop_instances.assert_not_called()
    assert result == []


def test_stop_for_real_calls_aws_with_the_ids():
    ec2 = MagicMock()
    result = stop_instances(ec2, ["i-0aaa111"], dry_run=False)
    ec2.stop_instances.assert_called_once_with(InstanceIds=["i-0aaa111"])
    assert result == ["i-0aaa111"]


def test_stop_with_no_instances_does_nothing():
    ec2 = MagicMock()
    assert stop_instances(ec2, [], dry_run=False) == []
    ec2.stop_instances.assert_not_called()


def test_start_for_real_calls_aws_with_the_ids():
    ec2 = MagicMock()
    start_instances(ec2, ["i-0bbb222"], dry_run=False)
    ec2.start_instances.assert_called_once_with(InstanceIds=["i-0bbb222"])


def test_run_action_stop_finds_running_instances_and_stops_them():
    ec2 = MagicMock()
    ec2.get_paginator.return_value.paginate.return_value = [SAMPLE_PAGE]
    result = run_action(ec2, "stop", dry_run=False)
    ec2.stop_instances.assert_called_once_with(InstanceIds=["i-0aaa111", "i-0bbb222"])
    assert result == ["i-0aaa111", "i-0bbb222"]


def test_run_action_defaults_to_dry_run():
    ec2 = MagicMock()
    ec2.get_paginator.return_value.paginate.return_value = [SAMPLE_PAGE]
    run_action(ec2, "stop")
    ec2.stop_instances.assert_not_called()


def test_run_action_rejects_unknown_action():
    with pytest.raises(ValueError):
        run_action(MagicMock(), "delete")
