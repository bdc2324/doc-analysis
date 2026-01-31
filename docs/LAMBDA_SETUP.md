# AWS Lambda Setup Guide

## Prerequisites
- AWS Account
- AWS CLI configured with credentials
- Python 3.11 or later

## Step 1: Create IAM Role for Lambda

1. Go to AWS Console → IAM → Roles
2. Click "Create Role"
3. Select "AWS service" → "Lambda"
4. Click "Next: Permissions"
5. Search and add these policies:
   - `AmazonTextractFullAccess`
   - `AmazonBedrockFullAccess`
   - `AmazonDynamoDBFullAccess`
   - `AmazonS3ReadOnlyAccess` (for reading from S3 bucket)
6. Name it: `file-analysis-lambda-role`
7. Click "Create Role"

## Step 2: Create DynamoDB Table

1. Go to AWS Console → DynamoDB → Tables
2. Click "Create table"
3. Table name: `file-analysis-results`
4. Primary key: `fileKey` (String)
5. Capacity: On-demand
6. Click "Create"

## Step 3: Create Lambda Function

### Via AWS Console:
1. Go to AWS Console → Lambda → Functions
2. Click "Create function"
3. Function name: `file-analysis-function`
4. Runtime: Python 3.11
5. Execution role: Use existing role → `file-analysis-lambda-role`
6. Click "Create function"

### Add Code:
1. In the function page, open Code editor
2. Delete default code
3. Copy contents from `lambda_function.py`
4. Create a layer for dependencies:
   - Create directory: `python/`
   - Install requirements: `pip install -r lambda/requirements.txt -t python/`
   - Zip folder: `zip -r lambda_layer.zip python/`
   - Go to Layers → Create layer → Upload zip
   - Select layer in function: Add layer

### Add Environment Variables:
1. In Lambda function → Configuration → Environment variables
2. Add: `RESULTS_TABLE_NAME` = `file-analysis-results`

### Increase Timeout:
1. Configuration → General configuration → Edit
2. Set Timeout to 5 minutes (300 seconds)
3. Set Memory to 512 MB

## Step 4: Create S3 Bucket Event Trigger

1. Go to AWS Console → S3
2. Create bucket: `file-analysis-uploads-{your-account-id}`
3. Go to the bucket → Properties → Event notifications
4. Create notification:
   - Event name: `file-upload-trigger`
   - Events: `s3:ObjectCreated:*`
   - Destination: Lambda function
   - Select `file-analysis-function`
5. Save

## Step 5: Configure S3 CORS (for React frontend)

1. Go to S3 bucket → Permissions → CORS
2. Add CORS configuration:
```json
[
  {
    "AllowedHeaders": ["*"],
    "AllowedMethods": ["GET", "PUT", "POST"],
    "AllowedOrigins": ["http://localhost:3000"],
    "ExposeHeaders": ["x-amz-version-id"],
    "MaxAgeSeconds": 3000
  }
]
```

## Step 6: Create IAM User for React App (Optional but Recommended)

1. IAM → Users → Create user: `react-app-user`
2. Permissions: Attach policies
   - `AmazonS3FullAccess` (scoped to your bucket)
   - `AmazonDynamoDBReadOnlyAccess`
3. Create access key for programmatic access
4. Save AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY

## Lambda Function Environment Variables (in .env for React)

```
REACT_APP_AWS_REGION=us-east-1
REACT_APP_S3_BUCKET_NAME=file-analysis-uploads-{your-account-id}
AWS_ACCESS_KEY_ID={your-key}
AWS_SECRET_ACCESS_KEY={your-secret}
```

## Testing the Lambda Function

1. In Lambda console, click "Test"
2. Create test event:
```json
{
  "Records": [
    {
      "s3": {
        "bucket": {
          "name": "file-analysis-uploads-{your-account-id}"
        },
        "object": {
          "key": "uploads/test-file.pdf"
        }
      }
    }
  ]
}
```
3. Run test and check CloudWatch logs

## Troubleshooting

- **Permission denied errors**: Check IAM role has all required permissions
- **Textract timeout**: Ensure Lambda timeout is 5+ minutes
- **Bedrock access denied**: Check model ID is available in your region
- **DynamoDB errors**: Verify table exists and name matches environment variable
