# CloudSafe - AWS Secure Cloud File Storage System

## Project Overview
CloudSafe is a cloud-based file storage application deployed on AWS EC2 and integrated with Amazon S3.

## Features
- User login authentication
- File upload, download and deletion
- Cloud storage dashboard
- Private Amazon S3 bucket
- IAM role-based access
- Secure SSH tunnel access
- CloudWatch monitoring and CPU alarm
- Automatic application startup using systemd

## Technologies Used
- Amazon EC2
- Amazon S3
- AWS IAM
- Amazon CloudWatch
- Amazon Linux 2023
- Python 3.12
- Flask and Boto3
- Gunicorn
- HTML, CSS and JavaScript
- Git and GitHub

## Architecture
Browser -> SSH Tunnel -> EC2 -> Gunicorn -> Flask -> Amazon S3

## Configuration
Set CLOUDSAFE_BUCKET and AWS_REGION environment variables before starting the application.
Create a local authentication configuration before running the application.

## Author
Akhilesh Yadav

## Installation and Setup

Requires Python 3.12, a private S3 bucket and an EC2 IAM role with bucket-specific permissions.

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export CLOUDSAFE_BUCKET="your-bucket-name"
export AWS_REGION="your-aws-region"
python setup_auth.py
gunicorn --bind 127.0.0.1:5000 app:app
```

Access the application through an encrypted SSH tunnel.
Open http://localhost:5000/login after configuring local port forwarding.

## Security Practices
- S3 Block Public Access
- IAM role-based access
- Password hashing
- Private SSH access
- Environment-based AWS configuration
- Sensitive files excluded from Git

  ## AWS Architecture Diagram

```mermaid
flowchart TD
    A[User / Web Browser] --> B[Secure SSH Tunnel - Port 22]
    B --> C[Amazon EC2 - Linux 2023]
    C --> D[Gunicorn - Port 5000]
    D --> E[Python Flask Application]
    E --> F[Amazon S3 Private Bucket]
    G[AWS IAM Role] -.-> E
    C --> H[Amazon CloudWatch]
    H --> I[CPU Alarm - 80%]
    J[Linux systemd Service] --> D
```

## Project Screenshots

### 1. CloudSafe Login Page
![Login Page](screenshots/login.png)

### 2. CloudSafe Dashboard
![Dashboard](screenshots/dashboard.png)

### 3. File Upload
![File Upload](screenshots/upload.png)

### 4. AWS EC2 Instance
![EC2 Instance](screenshots/ec2.png)

### 5. Amazon S3 Storage
![S3 Storage](screenshots/s3.png)

### 6. CloudWatch Monitoring
![CloudWatch](screenshots/cloudwatch.png)
