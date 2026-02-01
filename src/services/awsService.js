const AWS = require('aws-sdk');

// Configure AWS credentials
AWS.config.update({
  region: process.env.REACT_APP_AWS_REGION || 'us-east-1',
  accessKeyId: process.env.REACT_APP_AWS_ACCESS_KEY_ID,
  secretAccessKey: process.env.REACT_APP_AWS_SECRET_ACCESS_KEY
});

const s3 = new AWS.S3();
const dynamoDB = new AWS.DynamoDB.DocumentClient();

const S3_BUCKET_NAME = process.env.REACT_APP_S3_BUCKET_NAME;
const DYNAMODB_TABLE_NAME = 'cm-analysis-results';

/**
 * Upload file to S3
 * @param {File} file - The file to upload
 * @returns {Promise<{fileKey: string}>}
 */
export const uploadFileToS3 = async (file) => {
  const fileKey = `uploads/${Date.now()}-${file.name}`;
  
  const params = {
    Bucket: S3_BUCKET_NAME,
    Key: fileKey,
    Body: file.slice(),
    ContentType: file.type
  };

  try {
    await s3.upload(params).promise();
    return { fileKey };
  } catch (error) {
    throw new Error(`S3 upload failed: ${error.message}`);
  }
};

/**
 * Poll DynamoDB for analysis results
 * @param {string} fileKey - The S3 file key
 * @returns {Promise<Object|null>} Returns results or null if not ready
 */
export const pollForResults = async (fileKey) => {
  const params = {
    TableName: DYNAMODB_TABLE_NAME,
    Key: {
      fileKey: fileKey
    }
  };

  try {
    const result = await dynamoDB.get(params).promise();
    
    if (result.Item && result.Item.status === 'completed') {
      return {
        analysis: result.Item.analysis,
        timestamp: result.Item.timestamp
      };
    }
    
    return null;
  } catch (error) {
    console.error('Error polling results:', error);
    return null;
  }
};
