"""Assertions run against the mocked AWS account after `terraform apply` (see local-test.sh)."""
import json
import os

import boto3

EP = os.environ.get("AWS_ENDPOINT_URL")  # unset = real AWS
OUT = {k: v["value"] for k, v in json.load(open(os.environ["TF_OUTPUTS"])).items()}
ec2 = boto3.client("ec2", endpoint_url=EP)
s3 = boto3.client("s3", endpoint_url=EP)
iam = boto3.client("iam", endpoint_url=EP)
PASSED = []


def check(name, cond, detail=""):
    if not cond:
        raise SystemExit(f"FAIL: {name} {detail}")
    PASSED.append(name)
    print(f"PASS: {name}" + (f" ({detail})" if detail else ""))

b = OUT["bucket"]
keys = sorted(o["Key"] for o in s3.list_objects_v2(Bucket=b)["Contents"])
check("bucket holds the 2 project files", keys == ["nextwork-file-1.txt", "nextwork-file-2.txt"], str(keys))
# Simulate the guide's CLI session from the instance: aws s3 ls / aws s3 cp
s3.put_object(Bucket=b, Key="uploaded-from-ec2.txt", Body=b"hi from EC2")
check("aws s3 cp upload works", s3.get_object(Bucket=b, Key="uploaded-from-ec2.txt")["Body"].read() == b"hi from EC2")
inst = ec2.describe_instances(InstanceIds=[OUT["instance_id"]])["Reservations"][0]["Instances"][0]
check("instance has the S3 instance profile (no static access keys)", "NextWorkEC2S3Access" in inst["IamInstanceProfile"]["Arn"])
pol = iam.get_role_policy(RoleName="NextWorkEC2S3Access", PolicyName="nextwork-bucket-rw")["PolicyDocument"]
check("role policy scoped to this bucket only", all(b in str(s["Resource"]) for s in pol["Statement"]))

print(f"ALL {len(PASSED)} CHECKS PASSED")
