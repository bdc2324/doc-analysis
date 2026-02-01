import boto3
import json
import os
import time
from datetime import datetime
from urllib.parse import unquote_plus

# AWS clients
s3_client = boto3.client("s3")
textract_client = boto3.client("textract")
bedrock_client = boto3.client("bedrock-runtime")
dynamodb = boto3.resource("dynamodb")

# Environment
RESULTS_TABLE = os.environ.get("RESULTS_TABLE_NAME", "cm-analysis-results")
table = dynamodb.Table(RESULTS_TABLE)

# Claude system prompt
SYSTEM_PROMPT = """
You are an expert document analyst. Analyze the provided text and provide a concise, professional summary with key insights.
Focus on: main topics, key information, actionable items, and recommendations.
"""

# -------------------------
# Lambda entry point
# -------------------------
def lambda_handler(event, context):
    key = None

    try:
        # ---- Extract S3 info (URL-decode key!)
        bucket = event["Records"][0]["s3"]["bucket"]["name"]
        raw_key = event["Records"][0]["s3"]["object"]["key"]
        key = unquote_plus(raw_key)

        print(f"Bucket: {bucket}")
        print(f"Key: {key}")

        # ---- Textract
        extracted_text = extract_text_with_textract(bucket, key)

        if not extracted_text:
            raise Exception("No text extracted from document")

        # ---- Bedrock analysis
        analysis_result = analyze_with_bedrock(extracted_text)

        # ---- Store success
        store_results(key, analysis_result)

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Analysis completed",
                "fileKey": key
            })
        }

    except Exception as e:
        print(f"ERROR: {str(e)}")

        if key:
            store_error(key, str(e))

        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }

# -------------------------
# Textract dispatcher
# -------------------------
def extract_text_with_textract(bucket, key):
    if key.lower().endswith(".pdf"):
        return extract_text_from_pdf(bucket, key)
    else:
        return extract_text_from_image(bucket, key)

# -------------------------
# Image (PNG / JPG)
# -------------------------
def extract_text_from_image(bucket, key):
    response = textract_client.detect_document_text(
        Document={
            "S3Object": {
                "Bucket": bucket,
                "Name": key
            }
        }
    )
    return parse_textract_blocks(response.get("Blocks", []))

# -------------------------
# PDF (ASYNC REQUIRED)
# -------------------------
def extract_text_from_pdf(bucket, key):
    start_response = textract_client.start_document_text_detection(
        DocumentLocation={
            "S3Object": {
                "Bucket": bucket,
                "Name": key
            }
        }
    )

    job_id = start_response["JobId"]
    print(f"Started Textract job: {job_id}")

    # Poll job status
    while True:
        response = textract_client.get_document_text_detection(JobId=job_id)
        status = response["JobStatus"]

        if status == "SUCCEEDED":
            break
        elif status == "FAILED":
            raise Exception("Textract PDF job failed")

        time.sleep(1)

    # Collect all pages
    blocks = response.get("Blocks", [])
    next_token = response.get("NextToken")

    while next_token:
        response = textract_client.get_document_text_detection(
            JobId=job_id,
            NextToken=next_token
        )
        blocks.extend(response.get("Blocks", []))
        next_token = response.get("NextToken")

    return parse_textract_blocks(blocks)

# -------------------------
# Textract parser
# -------------------------
def parse_textract_blocks(blocks):
    lines = []

    for block in blocks:
        if block["BlockType"] == "LINE":
            lines.append(block.get("Text", ""))

    return "\n".join(lines).strip()

# -------------------------
# Bedrock (Claude 3)
# -------------------------
def analyze_with_bedrock(text):
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": f"Document Text:\n{text[:12000]}"
                }
            ]
        }
    ]

    response = bedrock_client.invoke_model(
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",
        contentType="application/json",
        accept="application/json",
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1024,
            "system": SYSTEM_PROMPT,
            "messages": messages
        })
    )

    response_body = json.loads(response["body"].read())
    return response_body["content"][0]["text"]

# -------------------------
# DynamoDB
# -------------------------
def store_results(file_key, analysis):
    table.put_item(
        Item={
            "fileKey": file_key,
            "status": "completed",
            "analysis": analysis,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

def store_error(file_key, error_message):
    table.put_item(
        Item={
            "fileKey": file_key,
            "status": "failed",
            "error": error_message,
            "timestamp": datetime.utcnow().isoformat()
        }
    )
