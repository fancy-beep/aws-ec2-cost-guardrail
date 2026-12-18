# AWS EC2 Cost Guardrail

A Python (boto3) AWS Lambda function that stops tagged non-production EC2 instances
on Friday evening and starts them on Monday morning, to cut idle cloud costs.

**Status:** work in progress, not yet deployed.

## Planned features
- Tag-based safety: only instances tagged `Schedule=office-hours` are touched
- Dry-run mode
- Scheduled with EventBridge Scheduler (Africa/Nairobi time)
- Deployed with CloudFormation
