# StudySync AI — Detailed AWS Free Tier Deployment Guide (Option A: EC2 + S3)

This guide walks through deploying the complete StudySync AI application on AWS Free Tier using the AWS CLI on Windows PowerShell.

---

## Prerequisites
- AWS Free Tier account
- AWS CLI v2 installed and configured (`aws configure`)
- Verify your identity:
  ```powershell
  aws sts get-caller-identity
  ```

---

## Phase 1: Launch & Configure the Backend on Amazon EC2 (`t2.micro` / `t3.micro`)

### 1.1 Create an SSH Key Pair
```powershell
cd d:\AWS_project\studysync-ai
aws ec2 create-key-pair --key-name studysync-key --query "KeyMaterial" --output text | Out-File -Encoding ascii studysync-key.pem
```

### 1.2 Create a Security Group (Ports 22 & 8000)
```powershell
$sgId = aws ec2 create-security-group --group-name studysync-sg --description "StudySync AI Backend" --query "GroupId" --output text
aws ec2 authorize-security-group-ingress --group-id $sgId --protocol tcp --port 22 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id $sgId --protocol tcp --port 8000 --cidr 0.0.0.0/0
Write-Host "Security Group ID: $sgId"
```

### 1.3 Launch Ubuntu Free Tier EC2 Instance
1. Open **AWS Console → EC2 → Launch Instance**.
2. Name: `studysync-backend`
3. AMI: **Ubuntu Server 24.04 LTS (HVM)** (Free tier eligible)
4. Instance type: **`t2.micro`** or **`t3.micro`** (Free tier eligible)
5. Key pair: Select `studysync-key`
6. Network settings: Select existing security group `studysync-sg`
7. Click **Launch instance**, then copy the **Public IPv4 address** (referred to below as `<EC2_IP>`).

### 1.4 Upload Backend & Seed SQLite Database
From Windows PowerShell:
```powershell
scp -i .\studysync-key.pem -r d:\AWS_project\studysync-ai\backend ubuntu@<EC2_IP>:~/backend
ssh -i .\studysync-key.pem ubuntu@<EC2_IP>
```

Inside the EC2 SSH session:
```bash
sudo apt update && sudo apt install -y python3-venv python3-pip
cd ~/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.database.seed
```

### 1.5 Create `.env` on EC2 (CORS + Secret Key)
Replace `YOUR_BUCKET_NAME` with the S3 bucket name you will create in Phase 2:
```bash
cat << 'EOF' > ~/backend/.env
APP_NAME=StudySync AI
ENVIRONMENT=production
SECRET_KEY=change-this-to-a-long-random-secret-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL=sqlite:///home/ubuntu/backend/studysync.db
CORS_ORIGINS=http://YOUR_BUCKET_NAME.s3-website-us-east-1.amazonaws.com
STUDY_PLAN_PROVIDER=local_rule_based
EOF
```

### 1.6 Run Backend as a Persistent `systemd` Service
```bash
sudo tee /etc/systemd/system/studysync.service > /dev/null << 'EOF'
[Unit]
Description=StudySync AI FastAPI Backend
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/backend
EnvironmentFile=/home/ubuntu/backend/.env
ExecStart=/home/ubuntu/backend/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable studysync
sudo systemctl start studysync
sudo systemctl status studysync
```

Verify from your Windows PowerShell:
```powershell
Invoke-RestMethod http://<EC2_IP>:8000/api/health
```

---

## Phase 2: Deploy the React Frontend to Amazon S3

### 2.1 Configure Production API URL & Build
In Windows PowerShell:
```powershell
cd d:\AWS_project\studysync-ai\frontend
"VITE_API_URL=http://<EC2_IP>:8000/api" | Out-File -Encoding utf8 .env.production
npm run build
```

### 2.2 Create S3 Bucket & Enable Static Website Hosting
Replace `YOUR_BUCKET_NAME` with a globally unique lowercase name (e.g., `studysync-ai-demo-2026`):
```powershell
aws s3 mb s3://YOUR_BUCKET_NAME --region us-east-1
aws s3 website s3://YOUR_BUCKET_NAME --index-document index.html --error-document index.html
aws s3api put-public-access-block --bucket YOUR_BUCKET_NAME --public-access-block-configuration "BlockPublicAcls=false,IgnorePublicAcls=false,BlockPublicPolicy=false,RestrictPublicBuckets=false"
```

### 2.3 Apply Public Read Bucket Policy & Upload `dist/`
Create `bucket-policy.json`:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::YOUR_BUCKET_NAME/*"
    }
  ]
}
```
Apply policy and sync files:
```powershell
aws s3api put-bucket-policy --bucket YOUR_BUCKET_NAME --policy file://bucket-policy.json
aws s3 sync d:\AWS_project\studysync-ai\frontend\dist s3://YOUR_BUCKET_NAME --delete
```

### 2.4 Open Your Live App
Visit:
`http://YOUR_BUCKET_NAME.s3-website-us-east-1.amazonaws.com`

Log in with:
- **Email:** `alex.morgan@studysync.edu`
- **Password:** `StudySync123!`

---

## Troubleshooting
- **CORS error in browser:** Ensure `CORS_ORIGINS` in `/home/ubuntu/backend/.env` exactly matches your S3 website URL (no trailing slash), then run `sudo systemctl restart studysync`.
- **API timeout:** Confirm EC2 Security Group `studysync-sg` allows inbound TCP port `8000` from `0.0.0.0/0`.
- **Clean up to avoid charges after 12 months:** Terminate the EC2 instance and empty/delete the S3 bucket.
