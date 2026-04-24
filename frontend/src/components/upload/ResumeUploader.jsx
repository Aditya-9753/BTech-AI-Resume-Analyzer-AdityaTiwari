import React, { useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { analyzeResume } from '../../api/analysisApi';

const ResumeUploader = ({ onSuccess }) => {
  const { token } = useAuth();
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') setDragActive(true);
    else if (e.type === 'dragleave') setDragActive(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setError(null);
    }
  };

  const handleChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a file');
      return;
    }

    setLoading(true);
    try {
      const result = await analyzeResume({
        file,
        mode: 'normal',
        job_level: null,
        token
      });
      onSuccess?.(result);
    } catch (err) {
      setError(err.message || 'Upload failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
            dragActive
              ? 'border-blue-500 bg-blue-50'
              : 'border-gray-300 hover:border-gray-400'
          }`}
        >
          <input
            type="file"
            onChange={handleChange}
            className="hidden"
            id="file-input"
            accept=".pdf,.docx"
          />
          <label htmlFor="file-input" className="cursor-pointer">
            <div className="text-4xl mb-2">📄</div>
            <p className="text-gray-700 font-semibold">
              {file ? file.name : 'Drag resume here or click to select'}
            </p>
            <p className="text-gray-500 text-sm mt-1">PDF or DOCX files only</p>
          </label>
        </div>

        {error && (
          <div className="bg-red-100 text-red-700 p-4 rounded-lg flex items-center gap-2">
            <span>❌</span> {error}
          </div>
        )}

        <button
          type="submit"
          disabled={!file || loading}
          className="w-full px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed font-semibold transition-colors flex items-center justify-center gap-2"
        >
          {loading ? '⏳ Uploading...' : '🚀 Analyze Resume'}
        </button>
      </form>
    </div>
  );
};

export default ResumeUploader;
