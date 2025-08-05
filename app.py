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

    image_id = images[0].get("ImageId")
    if not image_id:
        raise Exception("AMI found but ImageId is missing.")

    return image_id


def get_or_create_vpc():
    ec2 = boto3.resource("ec2")
    ec2_client = boto3.client("ec2")

    # Check if VPC with our tag already exists
    response = ec2_client.describe_vpcs(
        Filters=[
            {"Name": "tag:Name", "Values": ["MyVPC"]},
            {"Name": "state", "Values": ["available"]},
        ]
    )

    if response["Vpcs"]:
        # VPC already exists
        vpc_id = response["Vpcs"][0]["VpcId"]
        print(f"Using existing VPC: {vpc_id}")
        return vpc_id
    else:
        # Create new VPC
        vpc = ec2.create_vpc(CidrBlock="10.0.0.0/26")
        vpc.create_tags(Tags=[{"Key": "Name", "Value": "MyVPC"}])
        vpc.wait_until_available()
        print(f"Created new VPC: {vpc.id}")
        return vpc.id


def create_vpc():
    ec2 = boto3.resource("ec2")
    vpc = ec2.create_vpc(CidrBlock="10.0.0.0/26")
    vpc.create_tags(Tags=[{"Key": "Name", "Value": "MyVPC"}])
    vpc.wait_until_available()
    return vpc.id


def get_or_create_public_subnet(vpc_id):
    ec2 = boto3.resource("ec2")
    ec2_client = boto3.client("ec2")

    # Check if public subnet already exists
    response = ec2_client.describe_subnets(
        Filters=[
            {"Name": "vpc-id", "Values": [vpc_id]},
            {"Name": "tag:Name", "Values": ["MySubnet"]},
            {"Name": "state", "Values": ["available"]},
        ]
    )

    if response["Subnets"]:
        # Subnet already exists
        subnet_id = response["Subnets"][0]["SubnetId"]
        print(f"Using existing public subnet: {subnet_id}")
        return subnet_id
    else:
        # Create new subnet
        subnet = ec2.create_subnet(
            CidrBlock="10.0.0.0/28",
            VpcId=vpc_id,
            AvailabilityZone="us-west-2a",
        )
        subnet.create_tags(Tags=[{"Key": "Name", "Value": "MySubnet"}])
        print(f"Created new public subnet: {subnet.id}")
        return subnet.id


def get_or_create_private_subnet(vpc_id):
    ec2 = boto3.resource("ec2")
    ec2_client = boto3.client("ec2")

    # Check if private subnet already exists
    response = ec2_client.describe_subnets(
        Filters=[
            {"Name": "vpc-id", "Values": [vpc_id]},
            {"Name": "tag:Name", "Values": ["MyPrivateSubnet"]},
            {"Name": "state", "Values": ["available"]},
        ]
    )

    if response["Subnets"]:
        # Subnet already exists
        subnet_id = response["Subnets"][0]["SubnetId"]
        print(f"Using existing private subnet: {subnet_id}")
        return subnet_id
    else:
        # Create new subnet
        private_subnet = ec2.create_subnet(
            CidrBlock="10.0.0.16/28",  # Changed from 10.0.0.15/28 to avoid overlap
            VpcId=vpc_id,
            AvailabilityZone="us-west-2b",
        )
        private_subnet.create_tags(Tags=[{"Key": "Name", "Value": "MyPrivateSubnet"}])
        print(f"Created new private subnet: {private_subnet.id}")
        return private_subnet.id


def create_public_subnet(vpc_id):
    ec2 = boto3.resource("ec2")
    subnet = ec2.create_subnet(
        CidrBlock="10.0.0.0/28",
        VpcId=vpc_id,
        AvailabilityZone="us-west-2a",
    )
    subnet.create_tags(Tags=[{"Key": "Name", "Value": "MySubnet"}])
    return subnet.id


def create_private_subnet(vpc_id):
    ec2 = boto3.resource("ec2")
    private_subnet = ec2.create_subnet(
        CidrBlock="10.0.0.15/28",
        VpcId=vpc_id,
        AvailabilityZone="us-west-2b",
    )
    private_subnet.create_tags(Tags=[{"Key": "Name", "Value": "MyPrivateSubnet"}])
    return private_subnet.id


def get_or_create_internet_gateway(vpc_id):
    ec2 = boto3.resource("ec2")
    ec2_client = boto3.client("ec2")

    # Check if internet gateway already exists for this VPC
    response = ec2_client.describe_internet_gateways(
        Filters=[{"Name": "attachment.vpc-id", "Values": [vpc_id]}]
    )

    if response["InternetGateways"]:
        # Internet gateway already exists
        igw_id = response["InternetGateways"][0]["InternetGatewayId"]
        print(f"Using existing Internet Gateway: {igw_id}")
        return igw_id
    else:
        # Create new internet gateway
        igw = ec2.create_internet_gateway()
        igw.create_tags(Tags=[{"Key": "Name", "Value": "MyInternetGateway"}])
        vpc = ec2.Vpc(vpc_id)
        vpc.attach_internet_gateway(InternetGatewayId=igw.id)
        print(f"Created new Internet Gateway: {igw.id}")
        return igw.id


def create_route_table(vpc_id, igw_id, subnet_id):
    ec2 = boto3.resource("ec2")
    route_table = ec2.create_route_table(VpcId=vpc_id)
    route_table.create_tags(Tags=[{"Key": "Name", "Value": "Public Route Table"}])

    # Create a route to the internet gateway
    route_table.create_route(DestinationCidrBlock="0.0.0.0/0", GatewayId=igw_id)
    # Associate the route table with the public subnet
    route_table.associate_with_subnet(SubnetId=subnet_id)

    return route_table.id


def get_or_create_security_group(vpc_id):
    ec2 = boto3.resource("ec2")
    ec2_client = boto3.client("ec2")

    # Check if security group already exists
    try:
        response = ec2_client.describe_security_groups(
            Filters=[
                {"Name": "vpc-id", "Values": [vpc_id]},
                {"Name": "group-name", "Values": ["MySecurityGroup"]},
            ]
        )

        if response["SecurityGroups"]:
            # Security group already exists
            sg_id = response["SecurityGroups"][0]["GroupId"]
            print(f"Using existing security group: {sg_id}")
            return sg_id
    except Exception as e:
        print(f"Error checking for existing security group: {e}")

    # Create new security group
    security_group = ec2.create_security_group(
        GroupName="MySecurityGroup",
        Description="Security group for my EC2 instance",
        VpcId=vpc_id,
    )
    security_group.create_tags(Tags=[{"Key": "Name", "Value": "MySecurityGroup"}])

    # Allow SSH access
    security_group.authorize_ingress(
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            },
        ]
    )
    print(f"Created new security group: {security_group.id}")
    return security_group.id


def create_security_group(vpc_id):
    ec2 = boto3.resource("ec2")
    security_group = ec2.create_security_group(
        GroupName="MySecurityGroup",
        Description="Security group for my EC2 instance",
        VpcId=vpc_id,
    )
    security_group.create_tags(Tags=[{"Key": "Name", "Value": "MySecurityGroup"}])

    # Allow SSH access
    security_group.authorize_ingress(
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            },
        ]
    )
    return security_group.id


# Create an ec2 instance with minimal configuration with public IP
def create_ec2_instance():
    ami_id = get_amazon_linux_2023_ami()
    vpc_id = get_or_create_vpc()  # Use the new function
    subnet_id = get_or_create_public_subnet(vpc_id)  # Use new function
    security_group_id = get_or_create_security_group(vpc_id)  # Use new function
    igw_id = get_or_create_internet_gateway(vpc_id)  # Call once and store result
    route_table_id = create_route_table(vpc_id, igw_id, subnet_id)  # Pass subnet_id
    private_subnet_id = get_or_create_private_subnet(vpc_id)  # Use new function

    # Log the IDs of created resources
    print(f"AMI ID: {ami_id}")
    print(f"VPC ID: {vpc_id}")
    print(f"Public Subnet ID: {subnet_id}")
    print(f"Private Subnet ID: {private_subnet_id}")
    print(f"Security Group ID: {security_group_id}")
    print(f"Internet Gateway ID: {igw_id}")
    print(f"Route Table ID: {route_table_id}")
    print("Resources created successfully.")

    # Ensure all resources are created successfully
    if not all([ami_id, vpc_id, subnet_id, security_group_id, private_subnet_id]):
        raise Exception("Failed to create one or more resources.")

    # Create the EC2 instance
    print("Creating EC2 instance...")
    ec2 = boto3.resource("ec2")
    instance = ec2.create_instances(
        ImageId=ami_id,
        MinCount=1,
        MaxCount=1,
        InstanceType="t2.micro",
        KeyName="vockey",
        UserData=open("userdata.sh", "r").read(),
        TagSpecifications=[
            {
                "ResourceType": "instance",
                "Tags": [{"Key": "Name", "Value": "WebserverInstance"}],
            }
        ],
        NetworkInterfaces=[
            {
                "AssociatePublicIpAddress": True,
                "DeviceIndex": 0,
                "SubnetId": subnet_id,
                "Groups": [security_group_id],
            }
        ],
    )
    return instance[0].id


# Main execution
if __name__ == "__main__":
    try:
        instance_id = create_ec2_instance()
        print(f"EC2 instance created successfully with ID: {instance_id}")
    except Exception as e:
        print(f"An error occurred: {e}")
        raise
    finally:
        print("Script execution completed.")
