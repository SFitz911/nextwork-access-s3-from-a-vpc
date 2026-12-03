#!/usr/bin/env bash
# Real-AWS evidence: SSH in (EC2 Instance Connect, throwaway key) and run the guide's S3 CLI commands
# from the instance, using its instance-profile role (no access keys on the box or instance).
set -u
source "$(dirname "$0")/eic.sh"
OUT=$TF_OUTPUTS; I=$(jq -r .instance_id.value $OUT); B=$(jq -r .bucket.value $OUT)
wait_ssh $I || exit 1
eic_ssh $I "set -x; aws sts get-caller-identity --query Arn --output text | sed -E 's/[0-9]{12}/<ACCOUNT_ID>/'; aws s3 ls s3://$B; echo 'hi from EC2 in the NextWork VPC' > /tmp/from-ec2.txt; aws s3 cp /tmp/from-ec2.txt s3://$B/; aws s3 ls s3://$B; aws s3 cp s3://$B/nextwork-file-1.txt -; aws s3 ls 2>&1 | tail -1 | cut -c1-120" 2>&1
echo "(the last call, ListAllMyBuckets, is denied on purpose: the role is scoped to this one bucket)"
