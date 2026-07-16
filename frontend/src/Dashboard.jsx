import React, { useEffect, useState } from 'react';
import UploadImage from './UploadImage.jsx';
import ResultViewer from './ResultViewer.jsx';
import { analyzeImage } from './api.js';

function Dashboard({ onLogout }) {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!file) {
      setPreviewUrl('');
      return;
    }

    const objectUrl = URL.createObjectURL(file);
    setPreviewUrl(objectUrl);
    return () => URL.revokeObjectURL(objectUrl);
  }, [file]);

  const handleAnalyze = async () => {
    if (!file) {
      setError('Please upload an image first.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await analyzeImage(file);
      setResult(response);
    } catch (err) {
      setError('Analysis failed. Please check the backend or upload a valid image.');
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dashboard-shell">
      <header className="dashboard-header">
        <div>
          <h1>Diabetic Retinopathy Dashboard</h1>
          <p>Upload a retinal fundus image to detect exudates, hemorrhages, and microaneurysms.</p>
        </div>
        <button className="logout-button" onClick={onLogout}>
          Logout
        </button>
      </header>

      <UploadImage onFileSelected={setFile} previewUrl={previewUrl} />

      <div className="dashboard-actions">
        <button className="analyze-button" onClick={handleAnalyze} disabled={loading}>
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
        {error && <div className="error-message">{error}</div>}
      </div>

      {result && <ResultViewer result={result} />}
    </div>
  );
}

export default Dashboard;
