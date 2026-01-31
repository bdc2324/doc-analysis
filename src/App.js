import React, { useState } from 'react';
import './App.css';
import FileUpload from './components/FileUpload';
import AnalysisResults from './components/AnalysisResults';

function App() {
  const [currentPage, setCurrentPage] = useState('upload');
  const [analysisData, setAnalysisData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleAnalysisStart = () => {
    setCurrentPage('upload');
    setIsLoading(true);
  };

  const handleAnalysisComplete = (results) => {
    setAnalysisData(results);
    setIsLoading(false);
    setCurrentPage('results');
  };

  const handleReset = () => {
    setCurrentPage('upload');
    setAnalysisData(null);
  };

  return (
    <div className="app">
      {currentPage === 'upload' ? (
        <FileUpload 
          onAnalysisStart={handleAnalysisStart}
          onAnalysisComplete={handleAnalysisComplete}
          isLoading={isLoading}
        />
      ) : (
        <AnalysisResults 
          data={analysisData}
          onReset={handleReset}
        />
      )}
    </div>
  );
}

export default App;
