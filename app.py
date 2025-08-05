from ec2 import create_ec2_instance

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
