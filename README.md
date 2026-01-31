## File Analysis App - Architecture

### Data Flow

```
1. UPLOAD PHASE
   User selects file → React uploads to S3

2. PROCESSING PHASE
   S3 event trigger → Lambda function starts
   ├─ Extract text (Textract)
   ├─ Analyze text (Bedrock)
   └─ Store results (DynamoDB)

3. RETRIEVAL PHASE
   React polls DynamoDB every 2 seconds
   Results returned → Display on new page
```

### Component Overview

**Frontend (React):**
- `FileUpload`: File selection and upload interface
- `AnalysisResults`: Display analysis results
- `awsService`: AWS SDK integration

**Backend (Lambda):**
- Textract: Extracts text from documents
- Bedrock: AI analysis using Claude model
- DynamoDB: Stores results for frontend retrieval

### Services Used

| Service | Purpose | Cost |
|---------|---------|------|
| S3 | File storage | ~$0.023/GB |
| Lambda | Compute | Free tier: 1M requests |
| Textract | Text extraction | $0.15 per page |
| Bedrock | AI analysis | ~$0.003 per 1K input tokens |
| DynamoDB | Results storage | On-demand: $0.25 per million requests |

## Configuration

All configuration is environment-based through `.env` file.

**Required variables:**
- `REACT_APP_S3_BUCKET_NAME` - Your S3 bucket
- `REACT_APP_AWS_REGION` - AWS region (default: us-east-1)
- `AWS_ACCESS_KEY_ID` - IAM user credentials
- `AWS_SECRET_ACCESS_KEY` - IAM user credentials

## Security Notes

- Access keys should never be committed to git
- Use `.env` file (already in .gitignore)
- For production: use AWS Cognito or temporary credentials
- S3 bucket should have appropriate access controls
- Lambda runs in VPC with IAM role restrictions

## Customization

### Change Bedrock Model
Edit `lambda/lambda_function.py`, line with `modelId`:
```python
modelId='anthropic.claude-3-sonnet-20240229-v1:0'
```

Available models:
- `anthropic.claude-3-sonnet-20240229-v1:0` (Recommended)
- `anthropic.claude-3-opus-20240229-v1:0` (More powerful)
- `anthropic.claude-3-haiku-20240307-v1:0` (Faster)

### Modify System Prompt
Edit `lambda/lambda_function.py`, `SYSTEM_PROMPT` variable:
```python
SYSTEM_PROMPT = """Your custom prompt here"""
```

### Adjust Polling Interval
Edit `src/components/FileUpload.js`, polling timeout:
```javascript
const pollInterval = setInterval(async () => {
  // Change 2000 to adjust interval (milliseconds)
}, 2000);
```

### Change UI Colors
Edit `.css` files:
- `src/components/FileUpload.css` - Upload interface
- `src/components/AnalysisResults.css` - Results display
- `src/index.css` - Global styles
