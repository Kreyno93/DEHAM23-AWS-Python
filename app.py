import boto3


# Filter for Amazon Linux 2023 AMI
def get_amazon_linux_2023_ami():
    ec2 = boto3.client("ec2")
    response = ec2.describe_images(
        Filters=[
            {
                "Name": "name",
                "Values": ["amzn2-ami-hvm-*-x86_64-gp2"],
            },
            {
                "Name": "state",
                "Values": ["available"],
            },
        ],
        Owners=["amazon"],
    )

    images = response.get("Images", [])
    if not images:
        raise Exception("No Amazon Linux 2023 AMI found.")
    return images[0].get("ImageId")


# Create an ec2 instance with minimal configuration
def create_ec2_instance():
    ec2 = boto3.resource("ec2")
    instance = ec2.create_instances(
        ImageId="ami-070d5ebc329f499a5",
        MinCount=1,
        MaxCount=1,
        InstanceType="t2.micro",
        KeyName="test",
        # Userdata file "userdata.sh"
        UserData=open("userdata.sh", "r").read(),
    )
    return instance[0].id


create_ec2_instance()
print(get_amazon_linux_2023_ami())
print("EC2 instance created successfully.")
