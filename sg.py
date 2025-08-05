import boto3


# Create a security group for the web server
def create_webserver_sg(vpc_id):
    ec2 = boto3.resource("ec2")

    # Create the security group
    webserver_sg = ec2.create_security_group(
        GroupName="WebServerSG",
        Description="Security group for web server",
        VpcId=vpc_id,
    )

    # Allow inbound HTTP and HTTPS traffic
    webserver_sg.authorize_ingress(
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 80,
                "ToPort": 80,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            },
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            },
        ]
    )
    print(f"Security group created with ID: {webserver_sg.id}")

    # Return the security group ID for further use
    return webserver_sg.id


# Create a security group for the web server's access via ssh
def create_ssh_sg(vpc_id):
    ec2 = boto3.resource("ec2")

    # Create the security group
    ssh_sg = ec2.create_security_group(
        GroupName="SSHSecurityGroup",
        Description="Security group for SSH access",
        VpcId=vpc_id,
    )

    # Allow inbound SSH traffic
    ssh_sg.authorize_ingress(
        IpPermissions=[
            {
                "IpProtocol": "tcp",
                "FromPort": 22,
                "ToPort": 22,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
            }
        ]
    )
    print(f"SSH security group created with ID: {ssh_sg.id}")

    # Return the security group ID for further use
    return ssh_sg.id
