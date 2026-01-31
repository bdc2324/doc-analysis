# AWS IAM Permissions Setup

## Required Permissions by Service

### 1. S3 Permissions (For React App & Lambda)

**React App needs:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::file-analysis-uploads-*/uploads/*"
    }
  ]
}
```

**Lambda needs:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::file-analysis-uploads-*/*"
    }
  ]
}
```

### 2. Textract Permissions (Lambda)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "textract:DetectDocumentText",
        "textract:AnalyzeDocument",
        "textract:StartDocumentTextDetection"
      ],
      "Resource": "*"
    }
  ]
}
```

### 3. Bedrock Permissions (Lambda)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": "arn:aws:bedrock:*::foundation-model/anthropic.claude-3-sonnet*"
    }
  ]
}
```

### 4. DynamoDB Permissions

**Lambda needs (write):**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem"
      ],
      "Resource": "arn:aws:dynamodb:*:*:table/file-analysis-results"
    }
  ]
}
```

**React App needs (read):**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem"
      ],
      "Resource": "arn:aws:dynamodb:*:*:table/file-analysis-results"
    }
  ]
}
```

## Setup Instructions

### For Lambda Execution Role (file-analysis-lambda-role):

1. AWS Console → IAM → Roles → Create role
2. Service: Lambda
3. Add these managed policies:
   - `AmazonTextractFullAccess`
   - `AmazonBedrockFullAccess`
   - `AmazonDynamoDBFullAccess`
   - `AmazonS3ReadOnlyAccess`
4. Name: `file-analysis-lambda-role`

### For React App IAM User (react-app-user):

1. AWS Console → IAM → Users → Create user
2. Skip console password
3. Create access key (for programmatic access)
4. Add inline policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::file-analysis-uploads-*/uploads/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem"
      ],
      "Resource": "arn:aws:dynamodb:*:*:table/file-analysis-results"
    }
  ]
}
```

5. Save Access Key ID and Secret Access Key

## Environment Setup

Add to `.env` file in React project root:

```
REACT_APP_AWS_REGION=us-east-1
REACT_APP_S3_BUCKET_NAME=file-analysis-uploads-{your-account-id}
AWS_ACCESS_KEY_ID={from-react-app-user}
AWS_SECRET_ACCESS_KEY={from-react-app-user}
```

## Verification Checklist

- [ ] Lambda role created with required permissions
- [ ] S3 bucket created with CORS enabled
- [ ] DynamoDB table created
- [ ] React app IAM user created with programmatic access
- [ ] Lambda function has environment variables set
- [ ] All .env variables configured locally
- [ ] S3 event notification triggers Lambda
