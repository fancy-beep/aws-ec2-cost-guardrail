"""Helpers for finding and stopping/starting the EC2 instances the guardrail manages."""

import logging

import boto3

logger = logging.getLogger(__name__)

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


def stop_instances(ec2, instance_ids, dry_run=True):
    """Stop the given instances. In dry-run mode, only log what would happen."""
    if not instance_ids:
        logger.info("No instances to stop.")
        return []
    if dry_run:
        logger.info("DRY RUN: would stop %s", instance_ids)
        return []
    ec2.stop_instances(InstanceIds=instance_ids)
    logger.info("Stopped %s", instance_ids)
    return instance_ids


def start_instances(ec2, instance_ids, dry_run=True):
    """Start the given instances. In dry-run mode, only log what would happen."""
    if not instance_ids:
        logger.info("No instances to start.")
        return []
    if dry_run:
        logger.info("DRY RUN: would start %s", instance_ids)
        return []
    ec2.start_instances(InstanceIds=instance_ids)
    logger.info("Started %s", instance_ids)
    return instance_ids


def run_action(ec2, action, dry_run=True):
    """Stop running tagged instances, or start stopped tagged instances."""
    if action == "stop":
        ids = find_instances(ec2, "running")
        return stop_instances(ec2, ids, dry_run)
    if action == "start":
        ids = find_instances(ec2, "stopped")
        return start_instances(ec2, ids, dry_run)
    raise ValueError(f"Unknown action: {action!r}. Use 'stop' or 'start'.")


if __name__ == "__main__":
    # Needs an AWS account and credentials. Do not run until the account is ready.
    logging.basicConfig(level=logging.INFO)
    client = boto3.client("ec2")
    run_action(client, "stop", dry_run=True)
