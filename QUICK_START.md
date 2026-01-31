# Quick Start Checklist

## Before You Start
- [ ] AWS Account created
- [ ] AWS CLI configured
- [ ] Node.js 16+ installed
- [ ] Python 3.11+ installed

## Local Setup (5 minutes)
```bash
npm install
cp .env.example .env
# Edit .env with your values
npm start
```

## AWS Setup (30 minutes)

### Step 1: IAM Setup
1. Create Lambda role with policies (see docs/IAM_SETUP.md)
2. Create React app IAM user with access keys

### Step 2: Infrastructure
1. Create S3 bucket: `file-analysis-uploads-{account-id}`
2. Create DynamoDB table: `file-analysis-results`
3. Enable S3 CORS for localhost

### Step 3: Lambda Deployment
1. Copy code from lambda/lambda_function.py
2. Create Lambda function in AWS Console
3. Add dependencies layer from lambda/requirements.txt
4. Add S3 event trigger
5. Set environment variables

### Step 4: Configuration
1. Get S3 bucket name
2. Get AWS Access Key and Secret
3. Update .env file

## Run Locally

```bash
# Terminal 1: React app
npm start

# Terminal 2: Check AWS credentials
aws sts get-caller-identity
```

Visit `http://localhost:3000` and test file upload.

## File Structure

```
frontend-demo/
├── src/                    # React components
├── lambda/                 # AWS Lambda function
├── docs/                   # Setup guides
├── public/                 # Static files
├── package.json           # React dependencies
└── .env.example          # Environment template
```

## Debug Tips

1. Check browser console (F12) for errors
2. Review CloudWatch logs in AWS Lambda console
3. Verify .env variables are loaded: `npm start` shows env values
4. Test S3 upload via AWS Console
5. Test Lambda manually with sample event

## Support

- Lambda logs: AWS Console → Lambda → Logs → CloudWatch Logs
- S3 events: AWS Console → S3 → Properties → Event Notifications
- CORS issues: Check S3 bucket CORS configuration
