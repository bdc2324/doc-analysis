import React from 'react';
import './AnalysisResults.css';

function AnalysisResults({ data, onReset }) {
  if (!data) {
    return null;
  }

  return (
    <div className="results-container">
      <div className="results-card">
        <h1>Analysis Complete</h1>
        
        <div className="results-content">
          <div className="result-section">
            <h2>Results</h2>
            <p className="result-text">{data.analysis}</p>
          </div>
        </div>

        <button onClick={onReset} className="reset-button">
          Analyze Another File
        </button>
      </div>
    </div>
  );
}

export default AnalysisResults;
