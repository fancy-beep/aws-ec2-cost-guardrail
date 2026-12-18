from src.ec2_guardrail import extract_instance_ids

SAMPLE_PAGE = {
    "Reservations": [
        {
            "Instances": [
                {
                    "InstanceId": "i-0aaa111",
                    "State": {"Name": "running"},
                    "Tags": [{"Key": "Schedule", "Value": "office-hours"}],
                },
                {
                    "InstanceId": "i-0bbb222",
                    "State": {"Name": "running"},
                    "Tags": [{"Key": "Schedule", "Value": "office-hours"}],
                },
            ]
        },
        {
            "Instances": [
                {
                    "InstanceId": "i-0ccc333",
                    "State": {"Name": "running"},
                    "Tags": [{"Key": "Schedule", "Value": "office-hours"}],
                }
            ]
        },
    ]
}


def test_extracts_all_ids_from_one_page():
    assert extract_instance_ids([SAMPLE_PAGE]) == ["i-0aaa111", "i-0bbb222", "i-0ccc333"]


def test_extracts_ids_across_multiple_pages():
    assert extract_instance_ids([SAMPLE_PAGE, SAMPLE_PAGE]) == [
        "i-0aaa111", "i-0bbb222", "i-0ccc333"] * 2


def test_empty_response_gives_empty_list():
    assert extract_instance_ids([{"Reservations": []}]) == []
