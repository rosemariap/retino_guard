import React from 'react';

function UploadImage({ onFileSelected, previewUrl }) {
  return (
    <div className="upload-card">
      <label className="upload-label">
        Upload Retinal Fundus Image
        <input
          type="file"
          accept="image/*"
          onChange={(event) => {
            const selected = event.target.files?.[0] || null;
            onFileSelected(selected);
          }}
        />
      </label>
      {previewUrl && (
        <div className="preview-block">
          <h2>Preview</h2>
          <img className="preview-image" src={previewUrl} alt="Retinal preview" />
        </div>
      )}
    </div>
  );
}

export default UploadImage;
