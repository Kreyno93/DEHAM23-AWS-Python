#!/bin/bash

sudo yum update -y
echo "Updates completed." > /tmp/userdata.log

sudo yum install -y httpd
sudo systemctl start httpd
sudo systemctl enable httpd
echo "Apache installed and started." >> /tmp/userdata.log