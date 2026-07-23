import { useState, useRef, useCallback } from 'react';

export default function FileUpload({ onUpload, isLoading }) {
  const [dragging, setDragging] = useState(false);
  const [fileName, setFileName] = useState(null);
  const fileInput = useRef(null);

  const handleDragOver = useCallback((e) => {
    e.preventDefault();
    setDragging(true);
  }, []);

  const handleDragLeave = useCallback((e) => {
    e.preventDefault();
    setDragging(false);
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) {
      setFileName(file.name);
      onUpload(file);
    }
  }, [onUpload]);

  const handleClick = () => fileInput.current?.click();

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setFileName(file.name);
      onUpload(file);
    }
  };

  return (
    <div
      id="upload-zone"
      className={`upload-zone ${dragging ? 'dragging' : ''}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={handleClick}
    >
      <input
        ref={fileInput}
        type="file"
        accept=".csv"
        onChange={handleFileChange}
        style={{ display: 'none' }}
        id="file-input"
      />

      <div className="upload-icon">
        {isLoading ? '⏳' : '📁'}
      </div>

      <div className="upload-text">
        {isLoading
          ? `Uploading ${fileName || 'file'}...`
          : 'Drag & drop your CSV file here'
        }
      </div>

      <div className="upload-hint">
        {!isLoading && 'CSV with username and comment columns'}
      </div>

      {!isLoading && (
        <button type="button" className="browse-btn">
          Browse Files
        </button>
      )}
    </div>
  );
}
