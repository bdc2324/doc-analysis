import boto3
import json
import os
from datetime import datetime

s3_client = boto3.client('s3')
textract_client = boto3.client('textract')
bedrock_client = boto3.client('bedrock-runtime')
dynamodb = boto3.resource('dynamodb')

RESULTS_TABLE = os.environ.get('RESULTS_TABLE_NAME', 'file-analysis-results')
table = dynamodb.Table(RESULTS_TABLE)

SYSTEM_PROMPT = """
You are an expert document analyst. Analyze the provided text and provide a concise, professional summary with key insights. 
Focus on: main topics, key information, actionable items, and recommendations.
"""


def lambda_handler(event, context):
    """
    Lambda function triggered by S3 event to analyze uploaded files.
    Flow: Extract S3 event -> Get file -> Extract text with Textract -> Analyze with Bedrock -> Store in DynamoDB
    """
    try:
        # Extract S3 event details
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
        
        # Get file from S3
        file_content = s3_client.get_object(Bucket=bucket, Key=key)
        
        # Extract text using Textract
        extracted_text = extract_text_with_textract(file_content['Body'].read(), key)
        
        if not extracted_text:
            raise Exception("Failed to extract text from file")
        
        # Analyze with Bedrock
        analysis_result = analyze_with_bedrock(extracted_text)
        
        # Store results in DynamoDB
        store_results(key, analysis_result)
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Analysis completed',
                'fileKey': key
            })
        }
    
    except Exception as e:
        print(f"Error: {str(e)}")
        store_error(key, str(e))
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def extract_text_with_textract(file_bytes, file_name):
    """
    Extract text from uploaded file using AWS Textract.
    Supports: PDF, PNG, JPEG, and TIFF formats.
    """
    try:
        # Determine file type
        if file_name.lower().endswith('.pdf'):
            # For PDFs, use async API (simplified for demo - use sync for <3MB)
            response = textract_client.detect_document_text(
                Document={'Bytes': file_bytes}
            )
        else:
            # For images
            response = textract_client.detect_document_text(
                Document={'Bytes': file_bytes}
            )
        
        # Extract all text blocks
        extracted_text = ""
        for item in response.get('Blocks', []):
            if item['BlockType'] == 'LINE':
                extracted_text += item.get('Text', '') + '\n'
        
        return extracted_text.strip()
    
    except Exception as e:
        print(f"Textract error: {str(e)}")
        raise

def analyze_with_bedrock(text):
    """
    Analyze extracted text using Amazon Bedrock with Claude model.
    """
    try:
        # Prepare message for Bedrock
        messages = [
            {
                "role": "user",
                "content": f"System Prompt: {SYSTEM_PROMPT}\n\nDocument Text:\n{text[:5000]}"  # Limit to 5000 chars
            }
        ]
        
        # Call Bedrock Claude model
        response = bedrock_client.invoke_model(
            modelId='anthropic.claude-3-sonnet-20240229-v1:0',
            contentType='application/json',
            accept='application/json',
            body=json.dumps({
                "anthropic_version": "bedrock-2023-06-01",
                "max_tokens": 1024,
                "system": SYSTEM_PROMPT,
                "messages": messages
            })
        )
        
        # Parse response
        response_body = json.loads(response['body'].read().decode('utf-8'))
        analysis = response_body['content'][0]['text']
        
        return analysis
    
    except Exception as e:
        print(f"Bedrock error: {str(e)}")
        raise

def store_results(file_key, analysis_result):
    """
    Store analysis results in DynamoDB for React frontend to retrieve.
    """
    try:
        table.put_item(
            Item={
                'fileKey': file_key,
                'analysis': analysis_result,
                'status': 'completed',
                'timestamp': datetime.utcnow().isoformat()
            }
        )
    except Exception as e:
        print(f"DynamoDB error: {str(e)}")
        raise

def store_error(file_key, error_message):
    """
    Store error status in DynamoDB.
    """
    try:
        table.put_item(
            Item={
                'fileKey': file_key,
                'status': 'failed',
                'error': error_message,
                'timestamp': datetime.utcnow().isoformat()
            }
        )
    except Exception as e:
        print(f"Error storing error: {str(e)}")
