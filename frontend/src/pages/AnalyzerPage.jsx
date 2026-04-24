import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import ResumeUploader from '../components/upload/ResumeUploader';
import JobDescriptionInput from '../components/job/JobDescriptionInput';
import Navbar from '../components/layout/Navbar';

const AnalyzerPage = () => {
  const navigate = useNavigate();
  const { token } = useAuth();
  const [jobDescription, setJobDescription] = useState('');

  if (!token) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <p className="text-2xl font-bold text-gray-800 mb-4">🔐 Please log in first</p>
          <button
            onClick={() => navigate('/login')}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-semibold"
          >
            Login
          </button>
        </div>
      </div>
    );
  }

  const handleAnalysisSuccess = (response) => {
    const analysisData = response?.data || response;
    localStorage.setItem('lastAnalysis', JSON.stringify(analysisData));
    navigate('/result', { state: { result: analysisData } });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      <Navbar />

      <div className="max-w-4xl mx-auto px-4 py-12">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-4">
            📊 Resume Analyzer
          </h1>
          <p className="text-lg text-gray-600">
            Upload your resume and get instant analysis
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-8">
            <div className="bg-white p-8 rounded-lg shadow-lg border-2 border-blue-100">
              <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-2">
                📄 Upload Resume
              </h2>
              <ResumeUploader onSuccess={handleAnalysisSuccess} />
            </div>

            <div className="bg-white p-8 rounded-lg shadow-lg border-2 border-indigo-100">
              <JobDescriptionInput onJobDescriptionChange={setJobDescription} />
            </div>
          </div>

          <div className="bg-gradient-to-br from-blue-50 to-purple-50 p-6 rounded-lg border-2 border-blue-200 h-fit">
            <h3 className="font-bold text-lg text-gray-800 mb-4">✨ Features</h3>
            <ul className="space-y-3 text-sm text-gray-700">
              <li className="flex items-start gap-2">
                <span>🤖</span>
                <span>AI-powered precision analysis</span>
              </li>
              <li className="flex items-start gap-2">
                <span>📊</span>
                <span>Detailed score breakdown</span>
              </li>
              <li className="flex items-start gap-2">
                <span>🎯</span>
                <span>Job-level matching</span>
              </li>
              <li className="flex items-start gap-2">
                <span>💡</span>
                <span>Smart suggestions</span>
              </li>
              <li className="flex items-start gap-2">
                <span>🛡️</span>
                <span>ATS optimization</span>
              </li>
              <li className="flex items-start gap-2">
                <span>⚡</span>
                <span>Instant results</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AnalyzerPage;
