import boto3
from filterAMI import filter_ami
from vpc import create_vpc
from sg import create_webserver_sg, create_ssh_sg


# create ec2 instance
def create_ec2_instance():
    # Create VPC
    vpc_result = create_vpc()
    if not vpc_result:
        raise Exception("VPC creation failed.")

    vpc_id, public_subnet_id, private_subnet_id = vpc_result

    # Create security groups
    webserver_sg_id = create_webserver_sg(vpc_id)
    ssh_sg_id = create_ssh_sg(vpc_id)

    # Filter AMI
    ami_id = filter_ami()
    if not ami_id:
        raise Exception("No suitable AMI found.")

    # Create EC2 instance
    if not public_subnet_id:
        raise Exception("Public subnet ID is not available.")

    ec2 = boto3.resource("ec2")
    instance = ec2.create_instances(
        ImageId=ami_id,
        MinCount=1,
        MaxCount=1,
        InstanceType="t2.micro",
        KeyName="vockey",
        # Using userdata from file
        UserData=open("userdata.sh", "r").read(),
        NetworkInterfaces=[
            {
                "SubnetId": public_subnet_id,
                "AssociatePublicIpAddress": True,
                "Groups": [webserver_sg_id, ssh_sg_id],
                "DeviceIndex": 0,
            }
        ],
        TagSpecifications=[
            {
                "ResourceType": "instance",
                "Tags": [{"Key": "Name", "Value": "WebserverInstance"}],
            }
        ],
    )
    return instance[0].id
