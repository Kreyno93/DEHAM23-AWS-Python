import boto3

# Filter Amazon Linux 2023 AMI and newest


def filter_ami():
    ec2 = boto3.client("ec2")
    response = ec2.describe_images(
        Owners=["amazon"],
        Filters=[
            {"Name": "name", "Values": ["amzn2-ami-hvm-*-x86_64-gp2"]},
            {"Name": "state", "Values": ["available"]},
        ],
    )
    images = response["Images"]
    if not images:
        raise ValueError("No matching AMI found.")

    # Sort by creation date to get the newest
    newest_image = max(images, key=lambda x: x["CreationDate"])
    return newest_image["ImageId"]
