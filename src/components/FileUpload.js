import React, { useState } from 'react';
import { uploadFileToS3, pollForResults } from '../services/awsService';
import './FileUpload.css';

function FileUpload({ onAnalysisStart, onAnalysisComplete, isLoading }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [error, setError] = useState(null);

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setError(null);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file');
      return;
    }

    try {
      onAnalysisStart();
      const uploadResult = await uploadFileToS3(selectedFile);
      
      // Poll for results every 2 seconds
      const pollInterval = setInterval(async () => {
        const results = await pollForResults(uploadResult.fileKey);
        if (results) {
          clearInterval(pollInterval);
          onAnalysisComplete(results);
        }
      }, 2000);

      // Timeout after 5 minutes
      setTimeout(() => clearInterval(pollInterval), 300000);
    } catch (err) {
      setError(err.message || 'Upload failed');
    }
  };

  return (
    <div className="upload-container">
      <div className="upload-card">
        <h1>CM Demo</h1>
        
        <div className="upload-area">
          <input
            type="file"
            id="file-input"
            onChange={handleFileSelect}
            disabled={isLoading}
            accept=".pdf,.txt,.docx,.png"
          />
          <label htmlFor="file-input" className="file-label">
            {selectedFile ? selectedFile.name : 'Choose a file'}
          </label>
        </div>

        {error && <p className="error-message">{error}</p>}

        <button
          onClick={handleUpload}
          disabled={!selectedFile || isLoading}
          className="upload-button"
        >
          {isLoading ? 'Processing...' : 'Upload & Analyze'}
        </button>
      </div>
    </div>
  );
}

export default FileUpload;
