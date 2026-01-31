# Project Setup Instructions

## Prerequisites

- Node.js 16+ and npm
- Python 3.11+
- AWS Account with credentials configured
- Read both `docs/LAMBDA_SETUP.md` and `docs/IAM_SETUP.md`

## Local Development Setup

### 1. Install React Dependencies

```bash
cd /Users/brendancarney/Desktop/Projects/frontend-demo
npm install
```

### 2. Create `.env` File

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:
```
REACT_APP_S3_BUCKET_NAME=file-analysis-uploads-{your-account-id}
REACT_APP_AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-key-from-react-app-user
AWS_SECRET_ACCESS_KEY=your-secret-from-react-app-user
```

### 3. Configure AWS Credentials

Add your AWS credentials to `~/.aws/credentials`:

```
[default]
aws_access_key_id = YOUR_KEY_ID
aws_secret_access_key = YOUR_SECRET_KEY
```

### 4. AWS Setup (One-time)

Follow the complete guides:
1. [docs/IAM_SETUP.md](docs/IAM_SETUP.md) - Set up IAM roles and users
2. [docs/LAMBDA_SETUP.md](docs/LAMBDA_SETUP.md) - Deploy Lambda function

### 5. Run React App Locally

```bash
npm start
```

App will open at `http://localhost:3000`

## Project Structure

```
frontend-demo/
├── src/
│   ├── components/
│   │   ├── FileUpload.js          # Upload form component
│   │   ├── FileUpload.css
│   │   ├── AnalysisResults.js     # Results display component
│   │   └── AnalysisResults.css
│   ├── services/
│   │   └── awsService.js          # AWS S3 & DynamoDB integration
│   ├── App.js                     # Main app component
│   ├── App.css
│   ├── index.js
│   └── index.css
├── lambda/
│   ├── lambda_function.py         # Lambda handler code
│   └── requirements.txt           # Python dependencies
├── docs/
│   ├── IAM_SETUP.md              # IAM permissions guide
│   ├── LAMBDA_SETUP.md           # Lambda deployment guide
│   └── SETUP.md                  # This file
├── public/
│   └── index.html
├── package.json
└── .env.example
```

## Workflow

1. **User uploads file** → React sends to S3
2. **S3 triggers Lambda** → Lambda extracts text with Textract
3. **Lambda analyzes text** → Uses Bedrock for analysis
4. **Results saved** → Stored in DynamoDB with fileKey
5. **React polls DynamoDB** → Retrieves results when ready
6. **Results displayed** → New page shows analysis

## File Format Support

- PDF
- TXT
- DOCX (via Textract)
- PNG/JPEG (images with text)

## Troubleshooting

**"Cannot find module aws-sdk"**
- Run: `npm install aws-sdk`

**"Access Denied" errors**
- Check IAM permissions in `docs/IAM_SETUP.md`
- Verify .env variables are set correctly
- Ensure S3 bucket name is correct

**Lambda not triggering**
- Verify S3 event notification is configured
- Check Lambda function has correct bucket in trigger
- Review CloudWatch logs in Lambda console

**Textract/Bedrock errors**
- Check that APIs are available in your AWS region
- Verify Lambda has required IAM permissions
- Test Lambda function directly with sample event

## Build for Production

```bash
npm run build
```

Creates optimized build in `build/` directory.

## Next Steps (Optional)

- Add authentication (AWS Cognito)
- Deploy React app to S3 + CloudFront
- Add file type validation
- Implement retry logic for Lambda
- Add progress indicators
- Customize Bedrock system prompt
