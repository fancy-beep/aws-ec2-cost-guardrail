"""Helpers for finding the EC2 instances that the guardrail should manage."""

import boto3

TAG_KEY = "Schedule"
TAG_VALUE = "office-hours"


def extract_instance_ids(pages):
    """Collect instance IDs from a list of describe_instances response pages."""
    instance_ids = []
    for page in pages:
        for reservation in page.get("Reservations", []):
            for instance in reservation.get("Instances", []):
                instance_ids.append(instance["InstanceId"])
    return instance_ids


def find_instances(ec2, state, tag_key=TAG_KEY, tag_value=TAG_VALUE):
    """Return IDs of instances in the given state that carry the tag."""
    filters = [
        {"Name": f"tag:{tag_key}", "Values": [tag_value]},
        {"Name": "instance-state-name", "Values": [state]},
    ]
    paginator = ec2.get_paginator("describe_instances")
    pages = paginator.paginate(Filters=filters)
    return extract_instance_ids(pages)


if __name__ == "__main__":
    # Needs an AWS account and credentials. Do not run until the account is ready.
    client = boto3.client("ec2")
    print("Running:", find_instances(client, "running"))
