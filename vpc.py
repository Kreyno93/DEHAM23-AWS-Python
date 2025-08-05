import boto3


# Create VPC
def create_vpc():
    ec2 = boto3.resource("ec2")
    vpc = ec2.create_vpc(CidrBlock="10.0.0.0/16")
    vpc_id = vpc.id

    # Enable DNS support and DNS hostnames
    vpc.modify_attribute(EnableDnsSupport={"Value": True})
    vpc.modify_attribute(EnableDnsHostnames={"Value": True})

    # Create an internet gateway and attach it to the VPC
    igw = ec2.create_internet_gateway()
    vpc.attach_internet_gateway(InternetGatewayId=igw.id)

    # Create a public subnet
    public_subnet = ec2.create_subnet(
        CidrBlock="10.0.0.0/24",
        VpcId=vpc_id,
        AvailabilityZone="us-west-2a",  # Replace with your desired availability zone
    )
    public_subnet_id = public_subnet.id
    print(f"Public subnet created with ID: {public_subnet_id}")

    # Create a private subnet
    private_subnet = ec2.create_subnet(
        CidrBlock="10.0.1.0/24",
        VpcId=vpc_id,
        AvailabilityZone="us-west-2a",  # Replace with your desired availability zone
    )
    private_subnet_id = private_subnet.id

    # Create a route table for the public subnet
    route_table = ec2.create_route_table(VpcId=vpc_id)
    route_table.create_route(DestinationCidrBlock="0.0.0.0/0", GatewayId=igw.id)
    route_table.associate_with_subnet(SubnetId=public_subnet_id)

    # Tag the VPC
    ec2.create_tags(Resources=[vpc_id], Tags=[{"Key": "Name", "Value": "MyVPC"}])
    print(f"VPC created with ID: {vpc_id}")

    # Return the VPC ID for further use
    return vpc_id, public_subnet_id, private_subnet_id
