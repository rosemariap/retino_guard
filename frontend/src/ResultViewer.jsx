import React from 'react';

function ResultViewer({ result }) {
  const techniqueImages = [
    { key: 'grayscale', title: 'Grayscale', src: result.grayscale_image },
    { key: 'gaussian', title: 'Gaussian Blur', src: result.gaussian_blur_image },
    { key: 'clahe', title: 'CLAHE Enhanced', src: result.clahe_image },
    { key: 'processed', title: 'Final Lesion Detection', src: result.processed_image },
  ].filter((item) => Boolean(item.src));

  return (
    <div className="result-card">
      <div className="result-summary">
        <div>
          <h2>Analysis Result</h2>
          <p>
            Severity: <strong>{result.severity_level}</strong>
          </p>
          <p>
            Total lesions: <strong>{result.lesion_count}</strong>
          </p>
          <p>Exudates: {result.exudate_count}</p>
          <p>Hemorrhages: {result.hemorrhage_count}</p>
          <p>Microaneurysms: {result.microaneurysm_count}</p>
        </div>
        <div className="legend">
          <h3>Legend</h3>
          <div className="legend-item">
            <span className="legend-marker yellow" /> Exudates
          </div>
          <div className="legend-item">
            <span className="legend-marker red" /> Hemorrhage
          </div>
          <div className="legend-item">
            <span className="legend-marker blue" /> Microaneurysm
          </div>
        </div>
      </div>

      <div className="techniques-block">
        <h3>Image Processing Steps</h3>
        <div className="techniques-grid">
          {techniqueImages.map((item) => (
            <article key={item.key} className="technique-card">
              <h4>{item.title}</h4>
              <img src={item.src} alt={item.title} />
            </article>
          ))}
        </div>
      </div>
    </div>
  );
}

export default ResultViewer;
