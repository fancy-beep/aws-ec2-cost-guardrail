"""AWS Lambda entry point for the EC2 cost guardrail."""

import logging
import os

import boto3

from src.ec2_guardrail import run_action

logger = logging.getLogger()
logger.setLevel(logging.INFO)

VALID_ACTIONS = ("stop", "start")


def is_dry_run(event):
    """Dry-run unless the event or the DRY_RUN setting explicitly says 'false'."""
    value = event.get("dry_run", os.environ.get("DRY_RUN", "true"))
    return str(value).strip().lower() != "false"


def lambda_handler(event, context):
    """Called by AWS Lambda. Expects an event like {"action": "stop", "dry_run": true}."""
    action = event.get("action")
    if action not in VALID_ACTIONS:
        raise ValueError(f"Event must include 'action': one of {VALID_ACTIONS}, got {action!r}")

    dry_run = is_dry_run(event)
    logger.info("Guardrail started: action=%s dry_run=%s", action, dry_run)

    ec2 = boto3.client("ec2")
    changed = run_action(ec2, action, dry_run=dry_run)

    logger.info("Guardrail finished: action=%s dry_run=%s changed=%s", action, dry_run, changed)
    return {"action": action, "dry_run": dry_run, "changed": changed}
